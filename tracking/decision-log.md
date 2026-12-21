# Decision Log

Decisions are recorded with who made them. **Owner decisions** come from the repository owner. **Proposals** come from the AI assistant; all are now adopted or superseded, so none is waiting.

## Owner decisions

| ID | Date | Decision | Source prompt | Status |
| --- | --- | --- | --- | --- |

| D-034 | 21 Dec 2026 | The InvenTree Parts agentic QA work starts; the assessment brief is the requirements source and every line of it must be covered. | P-018 | Decided |
| D-035 | 21 Dec 2026 | Agent tool for the workflow and the video: Claude Code. | P-019 | Decided |
| D-036 | 21 Dec 2026 | API automation: pytest with requests (Python). | P-019 | Decided |
| D-037 | 21 Dec 2026 | UI automation: Playwright with Java. | P-019 | Decided |
| D-038 | 21 Dec 2026 | Test environments: local Docker InvenTree as the main target, and the public demo as a second target. | P-019 | Decided |
| D-039 | 21 Dec 2026 | Manual test cases are written in Markdown only. | P-020 | Decided |
| D-040 | 21 Dec 2026 | UI project build: Maven with JUnit 5. | P-020 | Decided |
| D-041 | 21 Dec 2026 | How the video is made (live generation or pre-generated) is decided after Phase 1 is done. | P-020 | Decided |
| D-042 | 21 Dec 2026 | Extras beyond the brief: HTML test reports, a CI workflow file, and a coverage map from each brief line to test IDs. | P-020 | Decided |
| D-043 | 21 Dec 2026 | Java target: Maven compiles with release 21 on the installed JDK 26 (the engineer said use the best one). | P-021 | Decided |
| D-044 | 21 Dec 2026 | HTML reports: the native ones (pytest-html for API, Maven Surefire for UI), from "fine" to the simpler option; to revisit if Allure is wanted. | P-021 | Decided |
| D-045 | 21 Dec 2026 | Phase 1 draft: 164 UI manual cases written; expected results come from the docs, the brief or "Verify" on the running instance. | P-022 | Decided |
| D-046 | 21 Dec 2026 | Phase 2a draft: 127 API manual cases written from the Part API schema; unstated status codes and behaviours are marked Verify. | P-023 | Decided |
| D-047 | 21 Dec 2026 | API test credentials come from environment variables; the suite exchanges them for a token. A view-only user covers the permission cases. | P-024 | Decided |
| D-048 | 21 Dec 2026 | The public demo is used for read-only tests only; the harness skips all other tests when INVENTREE_TARGET=demo. | P-024 | Decided |
| D-049 | 21 Dec 2026 | Phase 2b: 204 API tests written (pytest + requests); 12 cases stay manual only because their request shape is not in the schema we read. Not yet run against a live instance. | P-025 | Decided |
| D-050 | 21 Dec 2026 | Task 2, API runs: first run 127 failed / 77 passed, second 11 / 193, third 3 / 201 (local 1.7.7). Every failure so far was a test or test-data problem except API-EDGE-13: two parallel identical creates return 201 and 500. Owner decision: leave the test failing (no defect label, no expected-failure marker) until decided. Fixes are in `agents/fixes-log.md` (1 to 19). | Owner | Open: EDGE-13. Owner will guide the fix; remind at the Task 2 summary and before Task 6 |
| D-051 | 21 Dec 2026 | UI framework: JSON in the API helper is read with Gson (already a dependency of Playwright); no Jackson. | Owner | Decided |
| D-052 | 21 Dec 2026 | UI framework: JUnit Jupiter 5.14.5 (existing choice), not JUnit 6. | Owner | Decided |
| D-053 | 21 Dec 2026 | UI framework pins: Playwright for Java 1.66.1, JUnit Jupiter 5.14.5; plugin versions pinned from Maven Central when the pom is written. | Owner | Decided |
| D-054 | 21 Dec 2026 | Owner asked to add `data-testid` attributes. InvenTree 1.7.7 ships without them on the login page; adding them means patching and rebuilding the InvenTree frontend, so tests would run against a modified build. Decision: use stock InvenTree, no product changes; page objects use test ids where InvenTree has them, otherwise role and accessible name. | Owner | Decided |
| D-055 | 21 Dec 2026 | UI automation scope: cap at 45 tests (the plan's 30 to 45 and the 68 P1 cases cannot both hold). All brief-named cases in; 26 P1 cases excluded with reasons in docs/ui-selection.md. | Owner | Decided |
| D-056 | 21 Dec 2026 | Owner: use own judgement where possible and ask only what cannot be answered. Applied: Verify cases are automated (expected result confirmed on the instance and logged); duplicate-IPN setting may be changed by NEG-01/NEG-02 and restored; demo subset is UI-CAT-07, CAT-08, DET-01, DET-02. | Owner | Decided |
| D-057 | 21 Dec 2026 | UI batch 1 built: Maven pom (compiler 3.16.0, surefire and surefire-report 3.7.0, pinned from Maven Central), foundation and four tests. UI test data prefix is `QA<8 hex>U` so the existing cleanup script matches it. Not compiled in the sandbox (Maven Central is not reachable there); first compile and run happens on the Mac. | Claude | Batches 1 to 3 passed (15 of 15 on run 4; one fix in total, U-1). | Decided |

## Proposals by the assistant (all resolved)

| ID | Date | Proposal | Status |
| --- | --- | --- | --- |
| X-005 | 21 Dec 2026 | Superseded: API automation uses pytest with requests (D-036), UI automation uses Playwright with Java (D-037). | Superseded by D-036, D-037 |

## Assumptions

Assumptions are tracked separately in `docs/assumptions.md` (A1 to A40) and validated in week 1 (section 12 of the strategy).
| D-058 | 21 Dec 2026 | UI batches 5 and 6 built (revisions, view-only permissions, three flows). REV-07 and REV-13 (and NEG-11) assert the expected behaviour from the brief; the instance accepts both, so the two tests fail and are tagged `finding` (docs/findings.md F-2, F-3). The owner decides what to do with them, as for EDGE-13. | Decided |
| D-059 | 21 Dec 2026 | Owner instruction: failing UI tests are removed so the suite is green and the work can be wrapped up. UI-REV-07 and UI-REV-13 (with NEG-11) were removed because the instance accepts their invalid input (findings F-2 and F-3, docs/findings.md); they stay as manual cases. The API test for EDGE-13 is not covered by this instruction and stays as it is until the owner says otherwise. | Decided |
| D-060 | 21 Dec 2026 | The UI suite is not run against the public demo: its tests create their own data as admin, which the read-only demo does not allow. The API suite has a read-only demo run (19 passed, 1 skipped). | Claude | Decided |
