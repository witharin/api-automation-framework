import requests
from jsonschema import Draft202012Validator

# Share one contract across reads, creates and updates.
POST = Draft202012Validator({
    "type": "object",
    "required": ["id", "userId", "title", "body"],
    "properties": {
        "id": {"type": "integer", "minimum": 1},
        "userId": {"type": "integer", "minimum": 1},
        "title": {"type": "string", "minLength": 1},
        "body": {"type": "string", "minLength": 1},
    },
    "additionalProperties": False,
})

SAMPLE = {"userId": 1, "title": "API demo", "body": "First draft"}


def call(method, url, expected, payload=None):
    # Fail on unexpected redirects and bound connection and read waits.
    response = requests.request(method, url, json=payload, timeout=(5, 12),
                                allow_redirects=False)
    print(f"{method:6} {response.request.path_url} -> {response.status_code}")
    assert response.status_code == expected, response.text[:250]
    if expected == 204:
        assert response.content == b""
        return None

    # Check the media type before decoding the body.
    media = response.headers.get("Content-Type", "").split(";")[0]
    assert media.strip().lower() == "application/json"
    result = response.json()
    if expected in (200, 201) and method != "DELETE":
        POST.validate(result)
    return result
