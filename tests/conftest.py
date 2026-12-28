import requests
from threading import Thread

import pytest
from werkzeug.serving import make_server


from api_client import APIClient
from settings import settings
from server import create_app


@pytest.fixture
def base_url():
    # Port zero lets the OS select an available port.
    server = make_server("127.0.0.1", 0, create_app())
    thread = Thread(target=server.serve_forever, args=(0.02,), daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        # Release the socket even when an assertion fails.
        server.shutdown()
        thread.join()
        server.server_close()

@pytest.fixture
def http_session():
    # The context manager closes the pool even if the test raises.
    with requests.Session() as session:
        yield session


@pytest.fixture
def api_client(base_url, http_session):
    # Local tests always use the isolated loopback server.
    return APIClient(base_url, http_session, settings.timeout)


@pytest.fixture
def live_client(http_session):
    # Live tests use the configured HTTPS service without starting Flask.
    return APIClient(settings.base_url, http_session, settings.timeout)