# UI automation (Playwright for Java)

Drives the InvenTree web interface for the Parts module. Design: `docs/ui-framework-design.md`. Case selection: `docs/ui-selection.md`. Screen and label notes: `docs/ui-discovery.md`.

## Run

From the repository root, with `.env` filled in (see `.env.example`):

```
scripts/run-ui-suite.sh                       # all tests, headless
scripts/run-ui-suite.sh -Dgroups=P1           # one priority
UI_HEADED=true scripts/run-ui-suite.sh        # watch the browser
ENV_FILE=.env.demo scripts/run-ui-suite.sh -Dgroups=readonly   # public demo, read-only tests only
```

The first run downloads Chromium (Playwright does this itself). Output goes to `automation/ui/reports/<run>.txt`; the HTML report is in `target/` (the script prints its path). Failed tests leave a screenshot and a trace in `target/artifacts/<test>/` (open a trace with `npx playwright show-trace trace.zip`).

## How it works

- One browser per run; sign in once per user through the real login page; a fresh signed-in browser context per test.
- Each test creates its own data through the API with a unique `QA<8 hex>U` prefix and removes it afterwards. `scripts/cleanup_leftovers.py` removes leftovers of an aborted run.
- Tests contain no selectors. Locators live in `pages/` and `components/`. InvenTree has no `data-testid` except on the breadcrumb, so locators use its stable `aria-label` values, then role and text.
- `@Case("UI-...")` links a test to its manual case; `@Tag("P1")`/`@Tag("P2")` give priority; `@Tag("readonly")` marks tests that change nothing.
- On the public demo only `readonly` tests run (`TargetGuard`).

## Status

All six batches are built: 39 tests (43 manual cases; flows A, B and C cross screens and modules). Three runs in a row on the local InvenTree 1.7.7: all 39 passed (`agents/fixes-log.md`, "UI suite: stability record"). Ten fixes to agent output are logged as U-1 to U-10. UI-REV-07 and UI-REV-13 (with UI-NEG-11) were removed because the instance accepts their invalid input; they stay as manual cases (`docs/findings.md`). The UI suite is not run against the public demo (D-060).

Run: `scripts/run-ui-suite.sh`. Report: `target/reports/surefire.html`.
