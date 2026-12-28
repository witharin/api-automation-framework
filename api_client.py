"""HTTP transport for a single API. The caller owns the session."""

import requests


class APIClient:
    """Reusable client for HTTP API communication."""

    def __init__(
        self,
        base_url: str,
        session: requests.Session,
        timeout: tuple[float, float]
    ):
        # Preserve any existing API path prefix
        self.base_url = base_url.rstrip("/")

        # Reuse the session provided by the fixture
        self.session = session

        # Store connection and read timeout settings
        self.timeout = timeout

    def request(
        self,
        method: str,
        path: str,
        payload=None
    ) -> requests.Response:
        """Send an HTTP request and return its response."""

        # Enforce a consistent relative endpoint format
        if not path.startswith("/") or path.startswith("//"):
            raise ValueError(
                "Use an endpoint starting with one slash, e.g. /posts"
            )

        try:
            # Use the existing session for HTTP communication
            response = self.session.request(
                method,
                self.base_url + path,
                json=payload,
                timeout=self.timeout,
                allow_redirects=False,
            )

        except requests.RequestException as exc:

            # Add useful debugging information
            # Preserve the original exception and traceback
            exc.add_note(
                f"{method} {path.split('?')[0]} "
                "failed during HTTP transport"
            )

            raise

        # Print request details without query parameter values
        print(
            f"{method:6} "
            f"{path.split('?')[0]} "
            f"-> {response.status_code}"
        )

        # Return the original response for independent validation
        return response

    def get(self, path):
        """Retrieve a resource."""

        return self.request("GET", path)

    def post(self, path, payload):
        """Create a resource."""

        return self.request("POST", path, payload)

    def put(self, path, payload):
        """Replace a resource."""

        return self.request("PUT", path, payload)

    def patch(self, path, payload):
        """Partially update a resource."""

        return self.request("PATCH", path, payload)

    def delete(self, path):
        """Delete a resource."""

        return self.request("DELETE", path)