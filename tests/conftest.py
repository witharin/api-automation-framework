from threading import Thread

import pytest
from werkzeug.serving import make_server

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
