# ticket-api-tests

[![API tests](https://github.com/hzeroual1/ticket-api-tests/actions/workflows/ci.yml/badge.svg)](https://github.com/hzeroual1/ticket-api-tests/actions/workflows/ci.yml)
[![Allure report](https://img.shields.io/badge/report-Allure-orange)](https://hzeroual1.github.io/ticket-api-tests/)

A black-box API test framework for the [Event Ticket API](https://github.com/hzeroual1/ticket-api),
written in Python with pytest and requests. 87 tests run in about 2 seconds, on every pull
request, and the results are published as an
**[Allure report](https://hzeroual1.github.io/ticket-api-tests/)**.

The suite only knows a base URL and an API key, so the same tests check a local server, the
AWS dev stage (project 2) and a Kubernetes namespace (project 3).

## Test strategy

```mermaid
flowchart TB
    subgraph top[" "]
        E2E["Load and resilience<br/><i>project 4: k6 against AWS</i>"]
    end
    API["API, contract and negative tests: 87<br/><i>this repo, black-box over HTTP</i>"]
    UNIT["Unit tests: 37<br/><i>ticket-api repo, business rules with a fake clock</i>"]
    E2E --> API --> UNIT
```

Most checks sit where they are cheapest. **Unit tests** in the API repo cover the business rules
directly, including the ones that depend on time, using a fake clock. **This repo** tests the
running service from the outside, the way a client sees it: status codes, response shapes,
authentication, validation and what happens under parallel load. Slow, expensive tests (load,
resilience) stay at the top and run on demand.

| Area | What is checked | Tests |
| --- | --- | --- |
| Smoke | Health check and the full create → book → cancel flow | 2 |
| Events | Create, read, list, sort order, trimming, 404 and malformed IDs | 9 |
| Bookings | Totals, availability, sell-out, **overbooking rejected with state unchanged** | 11 |
| Cancellation | Seats released and rebookable, double cancel rejected | 6 |
| Authentication | Every protected endpoint without a key, wrong, empty and wrong-case keys | 11 |
| Validation | Equivalence classes and **boundary values** for every field, missing fields | 37 |
| Contract | Every response matches a strict consumer-side schema; OpenAPI lists all endpoints | 10 |
| Concurrency | 25 parallel buyers for 5 seats: exactly 5 succeed, nothing oversold | 1 |

Principles:

- **No fixed IDs or shared data.** Factories create fresh, realistic data for every test
  ([`framework/factories.py`](framework/factories.py)), so tests run in any order and against
  any environment without cleanup.
- **Negative tests check that nothing changed,** not just the status code. A rejected booking
  must leave `tickets_sold` as it was.
- **Contracts fail loudly.** The schemas in [`framework/schemas.py`](framework/schemas.py)
  forbid unknown fields, so an added, renamed or dropped field breaks the build instead of a
  client.
- **Every request is in the report.** The client records each call with request, response and
  timing as an Allure step; the API key is never logged.

## Layout

```
framework/
  client.py      HTTP client, one method per endpoint, Allure steps
  config.py      BASE_URL, API_KEY, timeouts from environment variables
  factories.py   test data with Faker
  schemas.py     response contract (pydantic)
tests/           one module per area, markers: smoke, contract, negative, concurrency
.github/workflows/
  ci.yml         starts the API in the runner, runs the suite, publishes Allure to Pages
  api-tests.yml  reusable workflow: run the suite against any deployed environment
```

## Run it in under 5 minutes

Needs Python 3.12+. Start the API from the [ticket-api](https://github.com/hzeroual1/ticket-api)
repo first (`uvicorn ticket_api.main:app`), then:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest                             # everything
pytest -m smoke                    # only the smoke tests
```

Point the suite somewhere else with environment variables:

| Variable | Default |
| --- | --- |
| `BASE_URL` | `http://127.0.0.1:8000` |
| `API_KEY` | `local-dev-key` |
| `REQUEST_TIMEOUT` | `10` seconds |
| `STARTUP_WAIT` | `30` seconds to wait for `/health` before giving up |

Allure report locally (needs Node.js, no Java):

```bash
pytest --alluredir=allure-results
npx allure@3 generate allure-results --output allure-report --open
```

## Using the suite from another repo

Any workflow can run these tests against a deployed environment and stop the pipeline if one
fails. See the header of [`api-tests.yml`](.github/workflows/api-tests.yml):

```yaml
api-tests:
  uses: hzeroual1/ticket-api-tests/.github/workflows/api-tests.yml@main
  with:
    base_url: https://dev.example.com
  secrets:
    api_key: ${{ secrets.DEV_API_KEY }}
```

## What I learned

- Keeping tests independent of data and environment makes the same suite reusable from a
  laptop up to a production gate.
- A concurrency test is the only black-box way to show an overbooking guard really holds.

## License

MIT
