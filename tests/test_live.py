"""Public writes are simulated, so each test is independent."""
import pytest

from .checks import SAMPLE, call

pytestmark = pytest.mark.live
URL = "https://jsonplaceholder.typicode.com/posts"


def test_read():
    post = call("GET", URL + "/1", 200)
    assert post["id"] == 1 and post["userId"] == 1


def test_create():
    post = call("POST", URL, 201, SAMPLE)
    assert post == {**SAMPLE, "id": 101}


def test_replace():
    assert call("PUT", URL + "/1", 200, SAMPLE) == {**SAMPLE, "id": 1}


def test_edit():
    original = call("GET", URL + "/1", 200)
    edit = {"title": "Updated"}
    assert call("PATCH", URL + "/1", 200, edit) == {**original, **edit}


def test_delete():
    assert call("DELETE", URL + "/1", 200) == {}


def test_missing():
    assert call("GET", URL + "/999999", 404) == {}
