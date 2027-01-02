# API Lab | Python + requests + pytest

## Demo

Create a draft, replace it, publish it and remove it. The lifecycle test
uses real HTTP on localhost. Each GET checks the stored state independently.

| Request | Expected | Evidence |
|---|---|---|
| POST /posts | 201 | Server assigns a positive ID |
| GET /posts/1 | 200 | Original draft matches |
| PUT /posts/1 | 200 | Full replacement accepted |
| GET /posts/1 | 200 | Body and author changed |
| PATCH /posts/1 | 200 | Title becomes Published |
| GET /posts/1 | 200 | Body and author survived |
| DELETE /posts/1 | 204 | Empty response |
| GET /posts/1 | 404 | Post no longer exists |

## Get started

Extract the archive, open a terminal inside api-lab and use Python 3.12.
Create an isolated environment with `python -m venv .venv`.
On macOS or Linux use python3 if needed and run `source .venv/bin/activate`.
In Windows PowerShell run `.\.venv\Scripts\Activate.ps1`.
Then run these commands in order.

```sh
python -m pip install -r requirements.txt
python -m pytest -q -s -k lifecycle
python -m pytest -v
python -m pytest -v -m live
python -m pytest -m "live or not live" --junitxml=results.xml
```

The first test command prints the demo. The next runs 55 offline cases.
The live command runs six public cases. The final command runs all 61 and
writes a report for CI. Deselected cases belong to the other group.
After installation, local tests work offline. No server startup or key is needed.

## Reading the project

1. Start with tests/test_posts.py. Follow the returned ID through the lifecycle.
   Parameterized cases repeat a check with different inputs.
2. Open tests/checks.py. The check helper checks status and JSON media type.
   The Draft 2020-12 schema checks required keys, types, minimum values and
   unexpected fields. Exact comparisons in the tests catch valid but wrong data.
3. tests/conftest.py starts a server per local API test and guarantees teardown.
   server.py implements the small Flask practice API in memory.
4. tests/test_live.py exercises [JSONPlaceholder](https://jsonplaceholder.typicode.com/).
   Writes are simulated. Each update uses an existing ID. DELETE expects 200 and
   an empty JSON object there. The local API uses 204 and an empty body.
5. pytest.ini isolates public traffic by default. requirements.txt pins direct
   dependencies. .github/workflows/tests.yml runs local tests on pushes and
   pull requests across Python 3.12–3.14 and uploads JUnit reports.

## Debugging exercise

Change the expected title in the final GET assertion to Draft, leaving the
PATCH payload unchanged. Run the demo to inspect pytest's dictionary diff.
Undo the change and rerun. For network errors, run the local suite first,
then retry just the public read with `python -m pytest -m live -k test_read -sv`.
Keep certificate verification enabled. Use only synthetic data on the public API.

## Next upgrades for 2027

Add a dependency lock file and scheduled update checks. Introduce an OpenAPI
contract and compare revisions in CI to flag breaking changes. Add property-based
tests for Unicode, whitespace and boundary values against localhost.

## HTML test reporting (v1.1.0)

Install the dependencies again after upgrading. Run the local suite and
open reports/report.html in a browser. Select a result to inspect its details.
The next default run replaces the file. Use a different filename to keep it.

```sh
python -m pip install -r requirements.txt
python -m pytest -v
python -m pytest -m live --html=reports/live.html
python -m pytest -m "live or not live" --html=reports/full.html
```

GitHub Actions runs the offline suite. Open a workflow run and download
the results artifact for your Python version. Extract the archive and open
reports/report.html or use results.xml in a JUnit-compatible tool.

Reports can contain logs, environment details and failed assertions.
Review them before sharing. Keep credentials out of test output.

## Environment Configuration (v1.2.0)

The framework supports centralized environment-based configuration
using python-dotenv.

### Setup

Install the required dependencies.

```bash
python -m pip install -r requirements.txt
```

Create a local environment file using PowerShell.

```powershell
Copy-Item .env.example .env
```

### Configuration Variables

| Variable | Default | Description |
|---|---|---|
| API_BASE_URL | https://jsonplaceholder.typicode.com | Live API root |
| API_CONNECT_TIMEOUT | 5 | Connection timeout in seconds |
| API_READ_TIMEOUT | 12 | Read timeout in seconds |

### Configuration Priority

1. Operating system and CI environment variables.
2. Local .env file.
3. Built-in default values.

### Configuration Testing

```bash
python -m pytest tests/test_settings.py -v
```

### Test Coverage

- 13 local API tests.
- 11 configuration tests.
- 6 public API tests.
- 12 HTTP client tests.
- 13 data-driven API scenarios.
- 6 dataset validation tests.
- 61 automated test cases in total.

### Important Notes

- Keep .env excluded from version control.
- Commit .env.example as a configuration template.
- Restart pytest after updating configuration.
- Invalid configuration stops test collection.
- Use disposable JSONPlaceholder-compatible test services only.
- Live tests perform POST, PUT, PATCH and DELETE requests.

## Reusable HTTP client (v1.3.0)

Use Python 3.12–3.14. No new packages are required. Each test requesting
api_client or live_client gets a session that closes during fixture teardown.
The local fixture targets a fresh Flask server. Only live_client uses API_BASE_URL.

```python
from .checks import check


def test_missing_post(api_client):
    response = api_client.get("/posts/999")
    assert check(response, 404) == {"error": "Post not found"}
```

APIClient returns a requests.Response. Use endpoint paths starting with one
slash. POST, PUT and PATCH accept a JSON payload. Redirects stay visible.
HTTP errors are available for assertions. Network exceptions retain their
type and include a method and path note. Writes are never retried by the client.

Run the 12 isolated client tests with python -m pytest tests/test_api_client.py -v.
The default CI command now runs 55 offline cases. The six live cases are opt-in.

## Data-Driven API Testing (v1.4.0)

The framework supports external JSON-based API test scenarios
using Pytest parameterization.

### Components

| File | Responsibility |
|---|---|
| tests/data/create_posts.json | External datasets |
| tests/data_loader.py | Dataset loading and validation |
| tests/test_create_posts.py | Parameterized API testing |
| tests/test_data_loader.py | Dataset validation tests |

### Features

- External JSON datasets.
- Positive and negative API testing.
- Boundary value testing.
- Unicode and special-character validation.
- Unique scenario identifiers.
- Dataset structure validation.
- Duplicate scenario detection.
- Automatic HTML reporting.

### Execute data-driven tests

```bash
python -m pytest tests/test_create_posts.py -v
```

### Execute data loader tests

```bash
python -m pytest tests/test_data_loader.py -v
```

### Execute a specific scenario

```bash
python -m pytest -v -k "unicode"
```

### Current test coverage

| Category | Test Cases |
|---|---:|
| Local API automation | 13 |
| Environment configuration | 11 |
| API client testing | 12 |
| Data-driven API scenarios | 13 |
| Dataset validation | 6 |
| Live API automation | 6 |
| Total | 61 |

### Adding new scenarios

Add a uniquely named JSON object to create_posts.json.

Each scenario requires an ID, payload and expected status.

Negative scenarios also require an expected error message.