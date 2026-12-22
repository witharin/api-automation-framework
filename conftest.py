"""Report settings shared by all tests."""

# Import the metadata storage key used by pytest-metadata
from pytest_metadata.plugin import metadata_key


def pytest_html_report_title(report):
    """
    Customize the HTML report title.

    Pytest-html calls this hook when preparing the report.
    """

    # Set a meaningful browser tab and report heading
    report.title = "API Automation Framework | Test Results"


def pytest_configure(config):
    """
    Configure project-specific report metadata.

    Pytest calls this hook during initialization.
    """

    # Access the metadata dictionary maintained by pytest-metadata
    metadata = config.stash[metadata_key]

    # Display the project name in the report environment section
    metadata["Project"] = "API Automation Framework"

    # Display the active test selection expression
    metadata["Marker filter"] = config.option.markexpr or "All tests"