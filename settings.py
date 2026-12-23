"""Read configuration once per pytest process without changing os.environ."""

# Access operating system environment variables
import os

# Create a structured configuration object
from dataclasses import dataclass

# Validate that timeout values are finite numbers
from math import isfinite

# Locate the configuration file independently of the working directory
from pathlib import Path

# Parse the API URL into individual components
from urllib.parse import urlsplit

# Read configuration values from a .env file
from dotenv import dotenv_values


# Locate the .env file beside settings.py
ENV_FILE = Path(__file__).with_name(".env")

# Default public API endpoint
DEFAULT_URL = "https://jsonplaceholder.typicode.com"


@dataclass(frozen=True)
class Settings:
    """Store validated application settings."""

    # Root URL used by live API tests
    base_url: str

    # Requests expects connection and read timeouts in seconds
    timeout: tuple[float, float]


def seconds(name, raw):
    """Validate and convert timeout values."""

    try:
        # Convert the environment variable into a number
        value = float(raw)

        # Reject zero, negative, infinite and NaN values
        if isfinite(value) and value > 0:
            return value

    except (TypeError, ValueError):
        # Handle missing or non-numeric values
        pass

    # Explain which configuration variable caused the failure
    raise ValueError(
        f"{name} must be a finite number greater than zero"
    )


def load_settings(path=ENV_FILE, environ=None):
    """Load and validate the project configuration."""

    # Read local configuration without changing system variables
    values = dotenv_values(path, interpolate=False)

    # Give operating system variables higher priority
    # Tests can supply their own dictionary for isolation
    values.update(
        os.environ if environ is None else environ
    )

    # Remove surrounding spaces and trailing slashes
    url = (
        values.get("API_BASE_URL", DEFAULT_URL) or ""
    ).strip().rstrip("/")

    try:
        # Split the URL into scheme, hostname, port and path
        parts = urlsplit(url)

        # Validate the basic structure of the API endpoint
        valid = (
            parts.scheme == "https"
            and parts.hostname
            and parts.username is None
            and parts.port != 0
            and not parts.netloc.endswith(":")
            and not any(
                c.isspace() or c in "?#\\"
                for c in url
            )
        )

    except ValueError:
        # Handle malformed URLs and invalid port numbers
        valid = False

    if not valid:
        raise ValueError(
            "API_BASE_URL must be an HTTPS base URL "
            "without credentials, query or fragment"
        )

    # Validate connection timeout
    connect = seconds(
        "API_CONNECT_TIMEOUT",
        values.get("API_CONNECT_TIMEOUT", "5")
    )

    # Validate read timeout
    read = seconds(
        "API_READ_TIMEOUT",
        values.get("API_READ_TIMEOUT", "12")
    )

    # Return the validated configuration object
    return Settings(url, (connect, read))


# Load settings once when the module is imported
settings = load_settings()