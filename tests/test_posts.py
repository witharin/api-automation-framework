import pytest
from jsonschema import ValidationError

from .checks import POST, SAMPLE, call


def test_lifecycle(base_url):
    created = call("POST", base_url + "/posts", 201, SAMPLE)
    # Follow the actual ID returned by the server.
    url = f"{base_url}/posts/{created['id']}"
    assert created == {**SAMPLE, "id": created["id"]}
    assert call("GET", url, 200) == created

    # Replace the full document, then change only its title.
    replacement = {"title": "Review", "body": "Second draft", "userId": 2}
    updated = {**replacement, "id": created["id"]}
    assert call("PUT", url, 200, replacement) == updated
    assert call("GET", url, 200) == updated
    edit = {"title": "Published"}
    assert call("PATCH", url, 200, edit) == {**updated, **edit}
    assert call("GET", url, 200) == {**updated, **edit}

    # Verify deletion with a second request.
    call("DELETE", url, 204)
    assert call("GET", url, 404) == {"error": "Post not found"}


@pytest.mark.parametrize("edit", [{"title": " "}, {"userId": True}, {"id": 99}, {}])
def test_rejected_edit_is_atomic(base_url, edit):
    created = call("POST", base_url + "/posts", 201, SAMPLE)
    url = f"{base_url}/posts/{created['id']}"
    error = call("PATCH", url, 400, edit)
    assert error["error"].startswith("Invalid")
    assert call("GET", url, 200) == created


def test_incomplete_put(base_url):
    created = call("POST", base_url + "/posts", 201, SAMPLE)
    url = f"{base_url}/posts/{created['id']}"
    assert call("PUT", url, 400, {"title": "Only"}) == {"error": "Invalid body"}


@pytest.mark.parametrize("method", ["GET", "PUT", "PATCH", "DELETE"])
def test_unknown_id(base_url, method):
    assert call(method, base_url + "/posts/999", 404) == {"error": "Post not found"}


# Deliberately malformed responses prove the contract can fail.
@pytest.mark.parametrize("bad", [SAMPLE, {**SAMPLE, "id": "1"}, {**SAMPLE, "id": 0}])
def test_schema_rejects_bad_ids(bad):
    with pytest.raises(ValidationError):
        POST.validate(bad)
