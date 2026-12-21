# UI automation framework: design for approval

Status: proposal (Task 3). Nothing is built until this is approved. Scope: the Parts module of InvenTree 1.7.7, driven through its web interface at `http://localhost/web/`.

## 1. Stack

| Part | Choice | Why |
| --- | --- | --- |
| Language and build | Java, Maven; compiled with `release 21` on JDK 26 | Decided (D-037, D-040, D-043) |
| Browser automation | Playwright for Java 1.66.1 (latest on Maven Central, 21 Dec 2026) | Decided; pinned |
| Test runner | JUnit Jupiter 5.14.5 (latest 5.x) | Decided as "JUnit 5". JUnit 6.1.3 also exists; see decision 2 |
| Reports | Maven Surefire plus `maven-surefire-report-plugin` (HTML) | Decided (D-044) |
| Browser | Chromium only | Browser download is done by Playwright itself on first start, so no extra Maven plugin is needed |

Nothing else is added. No AssertJ, Lombok, Allure, Jackson or Selenium. Assertions use Playwright's `PlaywrightAssertions` and JUnit's own assertions.

## 2. Folder layout (`automation/ui`)

```
pom.xml
src/test/java/qa/
  config/       Settings (reads the shared .env and environment variables)
  core/         PlaywrightSession, QaExtension (JUnit extension), AuthState, TargetGuard, Case (annotation)
  api/          ApiClient (Playwright APIRequestContext), Cleanup
  data/         Names (unique prefix), PartData builders
  components/   DataTable, Dialog, TabBar, Notification, NavBar
  pages/        LoginPage, PartsPage, PartDetailPage, CategoryPage, PartFormDialog
  tests/        PartsListTests, PartCreateTests, PartDetailTests, CategoryTests, FlowTests
src/test/resources/  junit-platform.properties
```

Tests contain intent only. Locators live in pages and components; a test never contains a selector.

## 3. Configuration

`Settings` reads the same variables as the API suite, from the shared `.env` at the repository root and then from real environment variables (which win): `INVENTREE_TARGET`, `INVENTREE_URL`, `INVENTREE_USERNAME`, `INVENTREE_PASSWORD`, `INVENTREE_VIEWER_USERNAME`, `INVENTREE_VIEWER_PASSWORD`. The `.env` file is read by a small parser in `Settings` (about 20 lines), so no library is needed. No secrets are stored in the repository, and a missing required value stops the run with a clear message.

Optional switches: `UI_HEADED=true` (show the browser), `UI_SLOWMO_MS` (debugging only).

## 4. How a test runs

1. **Browser:** one Playwright instance and one Chromium per run, started lazily and closed at the end.
2. **Sign-in once:** the first test that needs a user signs in through the real login page and saves the browser session (`storageState`) to `target/auth/admin.json` (and `viewer.json` for the view-only user). Every later test starts already signed in. The login page itself is tested separately with a context that has no stored session.
3. **Fresh context per test:** each test gets a new `BrowserContext` loaded from the stored session, so tests cannot leak cookies or page state into each other.
4. **Data:** a test creates what it needs through the API (`ApiClient`, token exchange as in the API suite), names it with a unique prefix (`QA`, 8 hex characters and `U`, so `scripts/cleanup_leftovers.py` also finds leftovers) and removes it afterwards through the same API. Tests do not depend on each other or on records already on the instance.
5. **On failure:** a screenshot and a Playwright trace (viewable with `playwright show-trace`) are saved to `target/artifacts/<test name>/`. Traces are kept only for failed tests.
6. **Order:** sequential by default (one test at a time). Parallel runs are not enabled.
7. **Retries:** none by default. If Task 5 shows a justified need, it is a documented setting, never a silent one.

## 5. Selector rules

In this order: (1) `data-testid`, (2) role plus accessible name, (3) label or placeholder, (4) visible text, only for static text. No XPath, no CSS chains that follow layout, no fixed sleeps; waiting is Playwright's auto-wait and web-first assertions.

What was observed so far: the login page has no `data-testid` at all. Its fields have accessible labels (`login-username`, `login-password`) and the button is "Log In", so rule 2 and 3 apply there. Whether the Parts pages carry test ids is checked during UI discovery (`docs/ui-discovery.md`, needs the admin sign-in) before any page object is written.

## 6. Tags, case links and reports

- `@Case("UI-...")` on each test links it to the manual case. A script reads these annotations to build `docs/coverage-map.md`.
- `@Tag("P1")` (or P2) for priority, and `@Tag("readonly")` for tests that change nothing, so they can run against the public demo.
- Run commands: `mvn test`; `mvn test -Dgroups=P1`; demo: `INVENTREE_TARGET=demo mvn test -Dgroups=readonly`.
- `TargetGuard` (a JUnit execution condition) refuses to run any test that is not tagged `readonly` when the target is the demo, and refuses to run against the demo URL when the target is not `demo`. Same rule as the API suite.
- Output: Surefire XML plus an HTML report from `maven-surefire-report-plugin` in `target/reports/`.

## 7. Decisions taken (21 Dec 2026)

1. JSON reading: Gson, which Playwright already brings in; no new dependency (D-051).
2. JUnit: the existing choice, JUnit Jupiter 5.14.5 (D-052).
3. Pins: Playwright 1.66.1 and JUnit 5.14.5. Plugin versions are pinned from Maven Central when the pom is written (D-053).
4. Test ids: stock InvenTree, no product changes (D-054). Page objects use `data-testid` where InvenTree already has one and otherwise role and accessible name, so tests run against the real released 1.7.7.
