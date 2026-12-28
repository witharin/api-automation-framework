import pytest
from jsonschema import ValidationError

from .checks import POST, SAMPLE, check


def test_lifecycle(api_client):
    created = check(api_client.post("/posts", SAMPLE), 201)
    # Follow the actual ID returned by the server.
    path = f"/posts/{created['id']}"
    assert created == {**SAMPLE, "id": created["id"]}
    assert check(api_client.get(path), 200) == created

    # Replace the full document, then change only its title.
    replacement = {"title": "Review", "body": "Second draft", "userId": 2}
    updated = {**replacement, "id": created["id"]}
    assert check(api_client.put(path, replacement), 200) == updated
    assert check(api_client.get(path), 200) == updated
    edit = {"title": "Published"}
    assert check(api_client.patch(path, edit), 200) == {**updated, **edit}
    assert check(api_client.get(path), 200) == {**updated, **edit}

    # Verify deletion with a second request.
    check(api_client.delete(path), 204)
    assert check(api_client.get(path), 404) == {"error": "Post not found"}


@pytest.mark.parametrize("edit", [{"title": " "}, {"userId": True}, {"id": 99}, {}])
def test_rejected_edit_is_atomic(api_client, edit):
    created = check(api_client.post("/posts", SAMPLE), 201)
    path = f"/posts/{created['id']}"
    error = check(api_client.patch(path, edit), 400)
    assert error["error"].startswith("Invalid")
    assert check(api_client.get(path), 200) == created


def test_incomplete_put(api_client):
    created = check(api_client.post("/posts", SAMPLE), 201)
    path = f"/posts/{created['id']}"
    assert check(api_client.put(path, {"title": "Only"}), 400) == {"error": "Invalid body"}


@pytest.mark.parametrize("method", ["GET", "PUT", "PATCH", "DELETE"])
def test_unknown_id(api_client, method):
    assert check(api_client.request(method, "/posts/999"), 404) == {"error": "Post not found"}


# Deliberately malformed responses prove the contract can fail.
@pytest.mark.parametrize("bad", [SAMPLE, {**SAMPLE, "id": "1"}, {**SAMPLE, "id": 0}])
def test_schema_rejects_bad_ids(bad):
    with pytest.raises(ValidationError):
        POST.validate(bad)