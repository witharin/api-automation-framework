import requests
from jsonschema import Draft202012Validator

# Import centralized project configuration
from settings import settings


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


def call(method, url, expected, payload=None):
    """Send an HTTP request and validate its response."""

    # Use timeout values from centralized configuration
    response = requests.request(
        method,
        url,
        json=payload,
        timeout=settings.timeout,
        allow_redirects=False
    )

    # Display request information during test execution
    print(
        f"{method:6} "
        f"{response.request.path_url} "
        f"-> {response.status_code}"
    )

    # Verify the expected HTTP status code
    assert response.status_code == expected, response.text[:250]

    # HTTP 204 responses must have an empty body
    if expected == 204:
        assert response.content == b""
        return None

    # Extract the response media type
    media = response.headers.get(
        "Content-Type", ""
    ).split(";")[0]

    # Verify JSON response format
    assert media.strip().lower() == "application/json"

    # Convert the JSON response into Python data
    result = response.json()

    # Validate successful post responses against the schema
    if expected in (200, 201) and method != "DELETE":
        POST.validate(result)

    return result