from jsonschema import Draft202012Validator

# Share one JSON Schema across GET, POST, PUT and PATCH responses
POST = Draft202012Validator({
    "type": "object",

    # These fields must exist in every valid post
    "required": ["id", "userId", "title", "body"],

    "properties": {
        "id": {
            "type": "integer",
            "minimum": 1
        },
        "userId": {
            "type": "integer",
            "minimum": 1
        },
        "title": {
            "type": "string",
            "minLength": 1
        },
        "body": {
            "type": "string",
            "minLength": 1
        },
    },

    # Reject unexpected response fields
    "additionalProperties": False,
})


# Reusable sample request payload
SAMPLE = {
    "userId": 1,
    "title": "API demo",
    "body": "First draft"
}


def check(response, expected):
    """Validate the HTTP outcome before attempting JSON decoding."""
    assert response.status_code == expected, response.text[:250]
    if expected == 204:
        assert response.content == b"", "204 must have an empty body"
        return None

    # Allow optional parameters such as charset=utf-8.
    media = response.headers.get("Content-Type", "").split(";")[0]
    assert media.strip().lower() == "application/json", media
    data = response.json()
    # Error documents and the simulated DELETE result have their own shapes.
    if expected in (200, 201) and response.request.method != "DELETE":
        POST.validate(data)
    return data