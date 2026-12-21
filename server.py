"""Small in-memory API used only on localhost."""
from itertools import count

from flask import Flask, request


def create_app():
    app = Flask(__name__)
    # Each test gets a fresh collection and ID sequence.
    posts = {}
    ids = count(1)

    @app.post("/posts")
    @app.route("/posts/<int:key>", methods=["GET", "PUT", "PATCH", "DELETE"])
    def post(key=None):
        if key is not None and key not in posts:
            return {"error": "Post not found"}, 404
        if request.method == "GET":
            return posts[key]
        if request.method == "DELETE":
            del posts[key]
            return "", 204

        # Only accept editable fields. The server owns the ID.
        data = request.get_json()
        fields = {"title", "body", "userId"}
        if not isinstance(data, dict) or not data or set(data) - fields:
            return {"error": "Invalid fields"}, 400

        # PATCH preserves omitted values. PUT requires the full resource.
        if request.method == "PATCH":
            data = {name: data.get(name, posts[key][name]) for name in fields}
        for name in ("title", "body"):
            if not isinstance(data.get(name), str) or not data[name].strip():
                return {"error": f"Invalid {name}"}, 400
        # Reject booleans, which Python treats as a subclass of int.
        if type(data.get("userId")) is not int or data["userId"] < 1:
            return {"error": "Invalid userId"}, 400

        creating = key is None
        if creating:
            key = next(ids)
        # Commit only after every field passes validation.
        posts[key] = {**data, "id": key}
        return posts[key], 201 if creating else 200

    return app
