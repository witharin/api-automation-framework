"""Test dataset validation using temporary JSON files."""

import json
import pytest

from .data_loader import load_cases


# Define a correctly structured negative test case
VALID = {
    "id": "draft",
    "payload": {},
    "status": 400,
    "error": "Invalid fields"
}


# Provide invalid datasets and expected validation messages
@pytest.mark.parametrize(
    "rows, message",
    [
        # Reject an empty dataset
        ([], "non-empty list"),

        # Reject duplicate test case IDs
        ([VALID, VALID], "unique"),

        # Reject an invalid payload type
        ([{**VALID, "payload": None}], "payload object"),

        # Reject an HTTP status represented as a string
        ([{**VALID, "status": "400"}], "status must"),

        # Reject an empty expected error message
        ([{**VALID, "error": ""}], "missing error"),
    ],

    # Set meaningful test names for reporting
    ids=[
        "empty",
        "duplicate-id",
        "invalid-payload",
        "string-status",
        "blank-error"
    ]
)
def test_invalid_cases(tmp_path, rows, message):
    """Verify rejection of incorrectly structured datasets."""

    # Create a temporary dataset path
    path = tmp_path / "cases.json"

    # Write test data into the temporary JSON file
    path.write_text(
        json.dumps(rows),
        encoding="utf-8"
    )

    # Verify the expected validation error
    with pytest.raises(ValueError, match=message):

        load_cases(path)


def test_broken_json(tmp_path):
    """Verify invalid JSON syntax is detected."""

    # Create a temporary JSON file
    path = tmp_path / "broken.json"

    # Write deliberately incomplete JSON
    path.write_text(
        "[",
        encoding="utf-8"
    )

    # Verify that the error includes the filename and location
    with pytest.raises(
        ValueError,
        match=r"broken\.json: .*line 1"
    ):

        load_cases(path)