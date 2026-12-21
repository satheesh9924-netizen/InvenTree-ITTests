# InvenTree Parts module: agent-assisted quality engineering

An AI-agent-assisted QA workflow for the **Parts module** of [InvenTree](https://github.com/inventree/InvenTree) (open-source inventory management, Python and Django): requirements analysis, manual test cases, API automation and UI automation. Everything was built and run against **InvenTree 1.7.7** in Docker on the author's Mac.

## What is here

```
.
├── README.md
├── agents/            prompts, system instructions, CLAUDE.md, log of every fix to agent output
├── test-cases/        ui-manual-tests.md (164 cases), api-manual-tests.md (127 cases)
├── automation/
│   ├── api/           pytest + requests (pytest-html report)
│   └── ui/            Playwright for Java, Maven, JUnit 5 (Surefire HTML report)
├── docs/              coverage map, findings, UI selection, discovery notes, local setup
├── scripts/           setup, run and cleanup scripts, coverage-map generator
├── tracking/          decision log, prompt log, plan
├── video/             RUNBOOK.md (script for the recording)
└── .github/workflows/ tests.yml
```

## Tool choices

| Area | Choice | Why |
| --- | --- | --- |
| Agent | Claude (see "How the work was produced") | Chosen by the owner |
| API automation | pytest and requests | Small, readable, good reporting |
| UI automation | Playwright for Java, Maven, JUnit 5 | The author's main language; Playwright waits for elements by itself |
| Reports | pytest-html and Maven Surefire HTML | Native, no extra tool |
| Environment | Local Docker InvenTree (main); public demo for read-only API cases | Tests create and delete their own data, which the shared demo must not allow |

## Run it

1. **Start InvenTree and write the settings file:** `scripts/setup-local-inventree.sh` (needs Docker; see `docs/local-setup.md`). It creates an admin and a view-only user with random passwords and writes a git-ignored `.env`. A template is in `.env.example`; nothing secret is in the repository.
2. **API suite:** `scripts/run-api-suite.sh` (details in `automation/api/README.md`). Report: `automation/api/reports/api-report.html`.
3. **UI suite:** `scripts/run-ui-suite.sh` (details in `automation/ui/README.md`; needs Java 21 or newer and Maven). Report: `automation/ui/target/reports/surefire.html`. Failure screenshots and traces: `automation/ui/target/artifacts/`.
4. **Three runs in a row:** `scripts/run-api-three.sh`, `scripts/run-ui-three.sh`.
5. **Clean up leftover test data:** `python3 scripts/cleanup_leftovers.py`.
6. **Rebuild the coverage map:** `python3 scripts/coverage_map.py`.

## Results

| Suite | Result on the local instance |
| --- | --- |
| API | 219 tests; several local runs: fully green when `API-EDGE-13` lands on a 400, and only that test failing when it lands on a 500 (see below). Public demo, read-only subset: 19 passed, 1 skipped. |
| UI | 39 tests (43 of the 164 manual cases; flows A, B and C cross several screens and modules). Three consecutive runs: all 39 passed each time, and the last run had nothing failing. |

`docs/coverage-map.md` lists every manual case and the test that covers it. `docs/ui-selection.md` says why 121 UI cases stay manual (the cap was 45 automated cases; every case the brief names is in).

## Findings about InvenTree 1.7.7

Details in `docs/findings.md`.

- **F-1 (open):** two identical part creates sent at the same moment: one gets 201, the other sometimes a 500 instead of a clean 400. The server log shows the database's `unique_part` constraint firing after the application's own duplicate check had passed for both requests. Intermittent (3 of 6 repeat runs). `API-EDGE-13` stays failing when it happens and is not hidden.
- **F-2:** a part can be set as a revision of its own revision, creating a loop.
- **F-3:** a revision of a revision is accepted.
- The screen hides inactive parts from the BOM and purchase-order pickers; the API accepts them.

F-2 and F-3 are kept as manual cases; their automated checks were removed on the owner's instruction so the UI suite is green.

## How the work was produced

Be exact about this section; the brief asks for honesty about what the agent did.

- The manual cases (UI and API) and the first version of the API tests were drafted by Claude in an earlier chat session from the InvenTree documentation, **before any run**. They had never been executed when this phase began.
- In this phase the same assistant ran them with the owner on a real instance (the owner ran commands on his Mac and pasted the output; the assistant read it), explored the screens in a browser to find reliable locators, wrote the Playwright suite in batches, and fixed what failed. The API suite went from 127 failures on its first run to 3, then to a passing set with one open finding. The UI suite needed 10 fixes over 7 runs. **Every fix and its reason is in `agents/fixes-log.md`.**
- Nothing was written by hand and then described as agent-generated. Prompts are in `agents/prompts.md` and `tracking/prompts-log.md`.

## Limits, stated plainly

- `.github/workflows/tests.yml` is written but has not been run on GitHub.
- The UI suite runs on the local instance only. The demo is read-only and shared, and the UI tests create their own data, so no UI test runs there.
- 121 UI cases are manual only; the reasons are in `docs/ui-selection.md`.
- UI-REV-03 checks that stock stays on the original part, not build orders or purchase orders.
- Behaviour was verified on InvenTree 1.7.7 only.
