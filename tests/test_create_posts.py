"""One isolated local POST test per JSON scenario."""

import pytest

# Import our existing response validation helper
from .checks import check

# Import the dataset directory and loader
from .data_loader import DATA, load_cases


# Generate an individual Pytest test for each JSON scenario
@pytest.mark.parametrize(
    "case",
    load_cases(DATA / "create_posts.json"),
    ids=lambda case: case["id"]
)
def test_create_post(api_client, case):
    """Validate post creation using external test data."""

    # Send the request using our v1.3.0 API client
    response = api_client.post(
        "/posts",
        case["payload"]
    )

    # Validate the expected status and response structure
    data = check(
        response,
        case["status"]
    )

    # Handle expected validation failures
    if case["status"] == 400:

        # Verify the exact error message
        assert data == {
            "error": case["error"]
        }

        return

    # Verify all submitted values and the generated ID
    assert data == {
        **case["payload"],
        "id": data["id"]
    }

    # Retrieve the newly created resource
    saved_response = api_client.get(
        f"/posts/{data['id']}"
    )

    # Confirm the API actually stored the submitted data
    assert check(saved_response, 200) == data