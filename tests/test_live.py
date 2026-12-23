"""Public writes are simulated, so each test is independent."""

import pytest

# Import environment-based configuration
from settings import settings

# Import the reusable request helper and sample data
from .checks import SAMPLE, call


# Mark every test in this module as a live API test
pytestmark = pytest.mark.live

# Construct the endpoint using the configured API base URL
URL = settings.base_url + "/posts"


def test_read():
    """Verify retrieval of an existing post."""

    post = call("GET", URL + "/1", 200)

    assert post["id"] == 1
    assert post["userId"] == 1


def test_create():
    """Verify simulated post creation."""

    post = call("POST", URL, 201, SAMPLE)

    # JSONPlaceholder returns a simulated new ID
    assert post == {**SAMPLE, "id": 101}


def test_replace():
    """Verify complete post replacement."""

    response = call(
        "PUT",
        URL + "/1",
        200,
        SAMPLE
    )

    assert response == {**SAMPLE, "id": 1}


def test_edit():
    """Verify partial post modification."""

    # Retrieve the original post
    original = call("GET", URL + "/1", 200)

    # Update only the title
    edit = {"title": "Updated"}

    response = call(
        "PATCH",
        URL + "/1",
        200,
        edit
    )

    # Ensure unchanged fields retain their original values
    assert response == {**original, **edit}


def test_delete():
    """Verify simulated deletion."""

    assert call("DELETE", URL + "/1", 200) == {}


def test_missing():
    """Verify a nonexistent resource returns HTTP 404."""

    assert call("GET", URL + "/999999", 404) == {}