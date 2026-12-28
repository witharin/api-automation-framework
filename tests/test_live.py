"""Public writes are simulated, so each test is independent."""
import pytest

from .checks import SAMPLE, check

pytestmark = pytest.mark.live


def test_read(live_client):
    post = check(live_client.get("/posts/1"), 200)
    assert post["id"] == 1 and post["userId"] == 1


def test_create(live_client):
    post = check(live_client.post("/posts", SAMPLE), 201)
    assert post == {**SAMPLE, "id": 101}


def test_replace(live_client):
    response = live_client.put("/posts/1", SAMPLE)
    assert check(response, 200) == {**SAMPLE, "id": 1}


def test_edit(live_client):
    # Both requests share this test's session.
    original = check(live_client.get("/posts/1"), 200)
    edit = {"title": "Updated"}
    assert check(live_client.patch("/posts/1", edit), 200) == {**original, **edit}


def test_delete(live_client):
    # JSONPlaceholder returns an empty JSON object for simulated deletes.
    assert check(live_client.delete("/posts/1"), 200) == {}


def test_missing(live_client):
    assert check(live_client.get("/posts/999999"), 404) == {}