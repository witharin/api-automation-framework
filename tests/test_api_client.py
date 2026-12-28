"""Test the client without sending network traffic."""
from unittest.mock import create_autospec

import pytest
import requests

from api_client import APIClient


@pytest.fixture
def session():
    # A session double records calls and lets us simulate network errors.
    mock = create_autospec(requests.Session, instance=True)
    mock.request.return_value.status_code = 200
    return mock


@pytest.fixture
def client(session):
    # Include a base path to catch accidental loss of API version prefixes.
    return APIClient("https://example.org/v1/", session, (2, 7))


@pytest.mark.parametrize("verb", ["get", "post", "put", "patch", "delete"])
def test_request_options(client, session, verb):
    payload = {"title": "Draft"} if verb in ("post", "put", "patch") else None
    send = getattr(client, verb)
    response = send("/posts", payload) if payload else send("/posts")

    # Verify the URL, HTTP verb and network settings in a single assertion.
    session.request.assert_called_once_with(
        verb.upper(), "https://example.org/v1/posts",
        json=payload, timeout=(2, 7), allow_redirects=False,
    )
    assert response is session.request.return_value


@pytest.mark.parametrize("path", ["posts", "//example.org", "https://example.org"])
def test_invalid_path_never_sent(client, session, path):
    with pytest.raises(ValueError, match="one slash"):
        client.get(path)
    session.request.assert_not_called()


def test_session_reuse(client, session):
    client.get("/posts/1")
    client.get("/posts/2")
    assert session.request.call_count == 2


def test_error_response_is_available(client, session):
    # Negative tests need the server's actual response.
    session.request.return_value.status_code = 404
    assert client.get("/missing").status_code == 404


@pytest.mark.parametrize("error", [requests.Timeout, requests.ConnectionError])
def test_transport_failure(client, session, error):
    session.request.side_effect = error("Simulated failure")
    with pytest.raises(error) as caught:
        client.post("/posts", {"title": "Draft"})
    assert "POST /posts" in caught.value.__notes__[0]
    # Retrying a write automatically could create duplicates.
    session.request.assert_called_once()