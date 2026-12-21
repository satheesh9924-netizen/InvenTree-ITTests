# API automation (pytest + requests)

Automates the cases in `../../test-cases/api-manual-tests.md`. Every test carries a `@pytest.mark.case("API-...")` marker, so the coverage map can link tests to cases.

## Setup (Mac or Linux)

```bash
cd automation/api
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp ../../.env.example ../../.env   # or run scripts/setup-local-inventree.sh; then:
set -a; source ../../.env; set +a
```

All settings are environment variables; nothing is stored in code. See the shared `.env.example` in the repository root.

## Run

| Goal | Command |
| --- | --- |
| Everything on the local Docker instance | `INVENTREE_TARGET=local pytest` |
| Only read-only tests (safe for the public demo) | `INVENTREE_TARGET=demo pytest -m readonly` |
| One area | `pytest tests/test_parts_list.py` |
| One manual case | `pytest -k "limit_boundaries"` or `pytest --collect-only -m "case"` |

Against the demo the harness itself skips every test that is not marked `readonly`, and it refuses to run if `INVENTREE_URL` is the demo while `INVENTREE_TARGET` is not `demo`.

Reports: `reports/api-report.html` (pytest-html) and `reports/observations.json` (see below).

## How the tests are written

- **Token login:** `conftest.py` calls `GET /api/user/me/token/` with the basic credentials, then sends `Authorization: Token <token>` on every call (InvenTree API docs, Authentication).
- **Own data:** each test creates records with a unique prefix and removes them at the end (parts are set inactive first, then deleted).
- **Parametrised:** attribute flags, length boundaries, invalid values, filters and ordering use `@pytest.mark.parametrize`.
- **Verify cases:** where the schema does not state the result (marker `verify`), the test records what the instance did in `reports/observations.json` and asserts only what is safe (no 5xx, state consistent with the answer, or a documented status). Those observations become the confirmed expected results in the manual cases.

## Not automated (manual only, with reason)

None. The cases that needed request shapes the schema page did not give (initial stock, initial supplier, duplicate, category parameter templates, bulk update, BOM copy) are automated in `tests/test_schema_driven.py` from the live schema of the instance (`reports/schema.json`, saved by `scripts/run-api-suite.sh`).

`API-CRUD-02` sets every writable field except `responsible` (an owner id).
