"""Load named POST scenarios before pytest starts execution."""

import json
from pathlib import Path


# Locate the data directory relative to this Python file
DATA = Path(__file__).parent / "data"


def load_cases(path):
    """Load and validate an external JSON dataset."""

    # Convert the supplied path into a Path object
    path = Path(path)

    try:
        # Support UTF-8 files with or without a Windows BOM
        cases = json.loads(
            path.read_text(encoding="utf-8-sig")
        )

    except (OSError, ValueError) as exc:

        # Include the filename in the error message
        raise ValueError(
            f"{path.name}: {exc}"
        ) from exc

    # Ensure the dataset contains at least one scenario
    if not isinstance(cases, list) or not cases:

        raise ValueError(
            f"{path.name}: expected a non-empty list"
        )

    # Track scenario names to detect duplicates
    seen = set()

    # Validate every scenario individually
    for index, case in enumerate(cases, start=1):

        # Provide the exact location of invalid data
        where = f"{path.name} row {index}"

        # Every scenario must be a JSON object
        if not isinstance(case, dict):

            raise ValueError(
                f"{where}: expected an object"
            )

        # Retrieve the scenario identifier
        name = case.get("id")

        # Reject missing, empty or duplicate IDs
        if (
            not isinstance(name, str)
            or not name.strip()
            or name in seen
        ):

            raise ValueError(
                f"{where}: expected a unique non-empty id"
            )

        # Register the validated scenario name
        seen.add(name)

        # The request body must be a JSON object
        if not isinstance(case.get("payload"), dict):

            raise ValueError(
                f"{where}: expected a payload object"
            )

        # Retrieve the expected response status
        status = case.get("status")

        # This dataset supports creation and validation failures
        if type(status) is not int or status not in (201, 400):

            raise ValueError(
                f"{where}: status must be 201 or 400"
            )

        # Define the permitted scenario keys
        keys = {"id", "payload", "status"}

        # Negative scenarios require an expected error message
        if status == 400:

            keys.add("error")

            if (
                not isinstance(case.get("error"), str)
                or not case["error"].strip()
            ):

                raise ValueError(
                    f"{where}: missing error message"
                )

        # Reject unexpected configuration fields
        if set(case) != keys:

            raise ValueError(
                f"{where}: unexpected fields"
            )

    # Return the validated dataset to Pytest
    return cases