# Plan: InvenTree Parts, agentic QA

Source: the assessment brief (not stored here). Every line of it is covered; `docs/coverage-map.md` will link each line to test IDs and files.

## Decided (owner)

| Area | Choice | Decision |
| --- | --- | --- |
| Agent tool | Claude Code | D-035 |
| API automation | pytest with requests (Python) | D-036 |
| UI automation | Playwright with Java, Maven and JUnit 5 | D-037, D-040 |
| Environments | Local Docker InvenTree (main) and the public demo | D-038 |
| Manual test cases | Markdown only | D-039 |
| Extras | HTML reports, CI workflow file, coverage map | D-042 |
| Video flow | Decided after Phase 1 | D-041 |

## Status (21 Dec 2026)

All phases are built and run on the local InvenTree 1.7.7. Open: API-EDGE-13 (owner decision pending, D-050); the video is recorded by the owner using `video/RUNBOOK.md`; the CI file has not been run on GitHub.

## Steps

| Step | Work | Output | Brief lines covered |
| --- | --- | --- | --- |
| 0 | Set up: run InvenTree in Docker; write the system instructions and prompt files; keep the prompt log | `agents/`, environment notes | Agent prompts and configuration; Docker rule |
| 1 | Phase 1: agent ingests the Parts docs and sub-pages and writes UI manual cases | `test-cases/ui-manual-tests.md` | Phase 1 items 1 and 2, all seven coverage bullets |
| 2 | Phase 2a: agent ingests the Part API schema and writes API manual cases | `test-cases/api-manual-tests.md` | Phase 2 items 1 and 2, all five bullets |
| 3 | Phase 2b: agent generates API automation; run it; log every fix and its reason | `automation/api/` | Phase 2 item 3, all four bullets |
| 4 | Phase 3: agent generates UI automation from the Phase 1 cases, with one cross-functional flow; run it; log fixes | `automation/ui/` | Phase 3, all four bullets |
| 5 | Evidence: passing run, HTML reports, CI file, coverage map, README | reports, `.github/workflows/`, `docs/coverage-map.md`, `README.md` | Submission structure |
| 6 | Video: generation of cases, generation of scripts from the API spec, test execution, one correction | `video/` | Section C |
