"""Test configuration without modifying the real .env file."""

import pytest

from settings import DEFAULT_URL, load_settings


def test_missing_file_uses_defaults(tmp_path):
    """Verify fallback values when .env does not exist."""

    # Use an isolated temporary directory
    config = load_settings(tmp_path / ".env", {})

    # Verify the default API endpoint
    assert config.base_url == DEFAULT_URL

    # Verify default connection and read timeouts
    assert config.timeout == (5, 12)


def test_environment_wins(tmp_path, monkeypatch):
    """Verify environment variable priority."""

    # Create a temporary configuration file
    path = tmp_path / ".env"

    # Write isolated test configuration
    path.write_text(
        "API_BASE_URL=https://example.org/api/\n"
        "API_CONNECT_TIMEOUT=2.5\n"
        "API_READ_TIMEOUT=7\n",
        encoding="utf-8"
    )

    # Remove existing variables that could affect this test
    monkeypatch.delenv("API_BASE_URL", raising=False)

    monkeypatch.delenv(
        "API_CONNECT_TIMEOUT",
        raising=False
    )

    # Temporarily override the file's read timeout
    monkeypatch.setenv("API_READ_TIMEOUT", "20")

    # Load the temporary configuration
    config = load_settings(path)

    # Verify trailing slash removal
    assert config.base_url == "https://example.org/api"

    # Confirm that environment variables take priority
    assert config.timeout == (2.5, 20)


@pytest.mark.parametrize(
    "key,value",
    [
        # Reject insecure HTTP endpoints
        ("API_BASE_URL", "http://example.org"),

        # Reject credentials embedded in URLs
        ("API_BASE_URL", "https://user:pass@example.org"),

        # Reject query parameters in the base URL
        ("API_BASE_URL", "https://example.org?x=1"),

        # Reject invalid port numbers
        ("API_BASE_URL", "https://example.org:bad"),

        # Reject zero connection timeout
        ("API_CONNECT_TIMEOUT", "0"),

        # Reject negative read timeout
        ("API_READ_TIMEOUT", "-1"),

        # Reject non-numeric timeout
        ("API_READ_TIMEOUT", "abc"),

        # Reject invalid floating-point values
        ("API_READ_TIMEOUT", "nan"),

        # Reject infinite timeout
        ("API_CONNECT_TIMEOUT", "inf"),
    ]
)
def test_invalid_setting_names_the_problem(
    tmp_path,
    key,
    value
):
    """Verify invalid configuration produces meaningful errors."""

    # Ensure the exception identifies the invalid setting
    with pytest.raises(ValueError, match=key):

        # Supply only the invalid setting under test
        load_settings(
            tmp_path / ".env",
            {key: value}
        )