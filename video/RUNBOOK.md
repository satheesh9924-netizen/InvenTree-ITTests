# Video runbook (10 to 15 minutes)

Goal: show the agent-assisted workflow end to end: test cases generated from the documentation, API automation generated from the API schema, a test run, and one correction of agent output.

Decided approach (the owner left this open, so this follows the "use your judgement" rule): show the pre-generated files, and generate **one** small piece live so the viewer sees the agent working.

## Before recording

- Docker running; InvenTree up (`scripts/setup-local-inventree.sh` already done; `curl http://localhost/api/` answers).
- Terminal in the repository folder, `.env` present, API virtual environment created (`automation/api/README.md`).
- Run `python3 scripts/cleanup_leftovers.py` for a clean instance.
- Browser tab on `http://localhost/web/` signed in as the admin user (do not show the password).
- Close anything that shows secrets. Do not open `.env`.

## Timeline

| Time | What to show | What to say |
| --- | --- | --- |
| 0:00 | `README.md` | The goal, the two suites, the folders, the tools and why (one sentence each) |
| 1:00 | `agents/system-instructions.md`, `agents/CLAUDE.md`, `agents/prompts.md` (top: how the work was produced) | The rules the agent follows; the prompts are kept; the honest origin note |
| 2:00 | **Generation of test cases.** `test-cases/ui-manual-tests.md`: the documentation gaps at the top, the case table, the Basis and `Verify` columns | Cases come from the Parts documentation; where the docs are silent the case says `Verify` and the result was confirmed on the instance |
| 4:00 | **Generation of scripts from the API spec.** Open the Part API schema page, then `test-cases/api-manual-tests.md` and one test in `automation/api/tests/test_parts_crud.py` | Cases and pytest tests come from the schema; the marker `@pytest.mark.case("API-...")` links test to case |
| 5:30 | **Live generation (about 2 minutes).** In Claude Code, ask for one new API test from one manual case that has no test yet (pick one marked Manual only in `docs/coverage-map.md`), then run only that test: `cd automation/api && pytest -k <name>` | The agent writes it from the case; I review before trusting it |
| 8:00 | **Test execution.** `scripts/run-api-suite.sh`, then open `automation/api/reports/api-report.html` | 200+ tests; one known open finding (API-EDGE-13: two parallel creates sometimes give a 500) |
| 9:30 | `scripts/run-ui-suite.sh` (add `HEADED` with `UI_HEADED=1` for a visible browser if wanted). While it runs, open `automation/ui/src/test/java/qa/tests/FlowTests.java` | Page objects, tests own their data and clean up; flow A (part to stock), B (assembly and BOM), C (inactive part) cross screens and modules |
| 12:00 | **One correction of agent output.** Open `agents/fixes-log.md`, pick row U-9 (a test that passed when it should not have) or U-4 | What the agent got wrong, how it was caught, what changed, and that it is logged |
| 13:00 | `docs/coverage-map.md`, `docs/findings.md` | Every brief line maps to an artefact; findings F-1 to F-3 are real product behaviour |
| 14:00 | Close: what is not covered (see README) | Honest limits: CI file not yet run on GitHub; UI suite runs on the local instance only |

## If something goes wrong on camera

- A test fails: say so, open the failure screenshot under `automation/ui/target/artifacts/` and move on; do not hide it.
- The instance is slow: wait; do not re-run mid-take.
- Keep each take under 15 minutes; trim the pauses afterwards.
