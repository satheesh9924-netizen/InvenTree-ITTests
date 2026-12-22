# Video runbook (12 to 14 minutes)

## What the brief asks the video to show (section C)

A screen recording of the end-to-end flow showing:

1. **The agent generating test cases from requirements.**
2. **The agent generating automation scripts from the API spec.**

Everything else in this runbook (running the suites, one correction, the findings) supports those two points. If time is short, cut the supporting parts and keep both generation segments whole.

## Use cases chosen, and why

| Segment | Use case | Why this one |
| --- | --- | --- |
| Live 1: cases from requirements | **Part Revisions** page of the Parts documentation: creating a revision, circular references, revision of a revision, unique codes | Small page, so the agent finishes in about two minutes. It is also the area where the real findings F-2 and F-3 came from, so the story continues later in the video |
| Live 2: scripts from the API spec | **`GET /api/part/` (Parts list): filtering, pagination, search**, written as parameterised pytest | The brief names data-driven tests. The list endpoint has many filters, so a table of inputs and expected results shows the value of the agent clearly |
| Run | Committed API suite, then the three **UI flows** (`FlowTests`): part with stock items across locations and totals; assembly with bill of materials; inactive part kept but not selectable | The brief asks for at least one cross-functional flow; these cross the part, stock, location and BOM screens |
| Correction | **U-5** in `agents/fixes-log.md`: the revision test checked the page address too early and matched the original part, so it looked right for the wrong reason; fixed to wait for a different part id, then green | Shows reviewing agent output and fixing it, which the rules require |
| Finding | **F-1 / API-EDGE-13**: concurrent duplicate create returns 500 instead of 400, with the server log | A defect found by a generated test |

## Before recording

- Docker running and InvenTree up: `curl -s http://localhost/api/ | head -c 100` answers.
- Terminal in the repository folder; `.env` loaded: `set -a; source .env; set +a`. Never open or show `.env`.
- Clean data: `python3 scripts/cleanup_leftovers.py`.
- Create the empty target folder: `mkdir -p video/live` (generated files land here, not over the committed ones).
- Claude Code installed and signed in; run `claude` once to confirm. Terminal font large (about 18 pt), window 1440 wide, notifications off.
- Browser tab 1: https://docs.inventree.org/en/stable/part/revision/ (check the exact address in the docs menu). Tab 2: https://docs.inventree.org/en/stable/api/schema/part/. Tab 3: InvenTree UI signed in as the admin user (do not show the password).
- Screen recorder: macOS `Cmd+Shift+5`, record the entire screen, microphone on. Do a 10-second test and play it back.
- Do one dry run of both live prompts beforehand. If the agent is slow on the day, say "this is sped up" and trim the wait while editing.

## Timeline

| Time | What to show | What to say |
| --- | --- | --- |
| 0:00 | `README.md` in the browser (GitHub) or editor | Goal, the two suites, the folders, tools chosen and why. One minute, no more |
| 1:00 | `agents/system-instructions.md`, `agents/CLAUDE.md` | The rules the agent follows: do not assume, mark unknowns `Verify`, tests own their data, log every fix |
| 2:00 | **Live 1.** Open the Part Revisions docs page. In Claude Code run the prompt below. Show the output file `video/live/ui-revision-cases.md` | The agent reads the requirement and writes cases with preconditions, steps, expected result, priority and basis. Where the docs are silent it writes `Verify` |
| 5:00 | Compare with `test-cases/ui-manual-tests.md`, section on revisions (open side by side) | The committed set is the reviewed version: I checked each `Verify` against the running instance and recorded what was observed |
| 6:00 | **Live 2.** Open the Part API schema page. In Claude Code run the prompt below. Show `video/live/test_parts_list_generated.py`, then run it: `automation/api/.venv/bin/pytest video/live/test_parts_list_generated.py -q` (from the repository root) | The agent reads the schema and writes pytest tests with a table of filter inputs and expected results. Status code, response shape and business rule are all asserted. Say plainly if any generated test fails and why; that is the review step |
| 9:00 | **Run.** `scripts/run-api-suite.sh`; open `automation/api/reports/api-report.html` | 219 tests; one known intermittent finding |
| 10:00 | **UI flows.** `UI_HEADED=true scripts/run-ui-suite.sh -Dtest=FlowTests` (about 25 seconds, browser visible); open `automation/ui/target/reports/surefire.html` after | Data is created through the API, the browser then checks stock rows, totals, the BOM and the inactive-part rules. Each test removes its own data |
| 11:30 | **One correction.** Open `agents/fixes-log.md`, row U-5 | What the agent produced, how it was caught, the edit in `RevisionTests`, and the green re-run (`UI_HEADED=true scripts/run-ui-suite.sh -Dtest=RevisionTests`) |
| 12:30 | `docs/findings.md` F-1, then the server log line `duplicate key value violates unique constraint "unique_part"` | A generated concurrency test found an intermittent 500. Not a certain reproduction every time |
| 13:30 | `docs/coverage-map.md`, then the repository tree | Every manual case maps to a test or is marked manual only. Close |

## The two live prompts

Run each from the repository root in Claude Code. Copy them exactly.

**Prompt 1 (cases from requirements):**
> Read https://docs.inventree.org/en/stable/part/revision/ . Using only what that page states, write UI manual test cases for part revisions in Markdown: creating a revision, the constraints (circular references, unique codes, template restrictions, revision of a revision), and negative and boundary scenarios. One row per case: ID, title, preconditions, numbered steps, expected result, type (Positive, Negative, Boundary), priority, basis. Where the page does not state the behaviour, write Verify as the expected result. Save to video/live/ui-revision-cases.md.

**Prompt 2 (scripts from the API spec):**
> Read https://docs.inventree.org/en/stable/api/schema/part/ and find GET /api/part/ . Write pytest tests with requests for its filtering, pagination (limit and offset) and search. Use pytest.mark.parametrize with a table of inputs and expected results. Read the base URL and the API token from environment variables INVENTREE_URL and INVENTREE_TOKEN; create the parts the tests need and delete them afterwards. Assert status code, response shape and the business rule for each case. Save to video/live/test_parts_list_generated.py. Do not guess behaviour the schema does not state; mark those cases with a comment.

Note: the committed suite exchanges the username and password for a token itself. For the live demo, export a token first: `export INVENTREE_TOKEN=$(curl -s -u "$INVENTREE_USERNAME:$INVENTREE_PASSWORD" "$INVENTREE_URL/api/user/me/token/?name=video-demo" | python3 -c 'import sys,json;print(json.load(sys.stdin)["token"])')`. Do this before you start recording, and do not print the token.

## If something goes wrong on camera

- The agent is slow or loops: say so, stop it, and use the output from your dry run. Say that it is from a rehearsal.
- A generated test fails: that is useful. Say what failed and fix it in front of the viewer, or note it as the review step.
- A committed test fails: open the failure screenshot under `automation/ui/target/artifacts/`, say what it is, and move on.
- EDGE-13 passes this time: it is intermittent. Show the logged failure from `docs/findings.md` instead.
- Instance slow after many runs: run `python3 scripts/cleanup_leftovers.py` before the take.
- Anything that shows a password or token: stop, cut that part, and re-record it.

## After recording

Put the file in `video/` or upload it and put the link in `video/README.md`. Delete or keep `video/live/` (keeping it shows the live output; it is not part of the committed suites).
