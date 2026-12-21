# Instructions for the agent (project file)

This file is the project instruction file for the agent. The longer version, with sources, is `system-instructions.md`.

- Scope: the Parts module of InvenTree only (Python and Django, open source). The target is a local Docker instance; the public demo is read-only.
- Cover every line of the assessment brief. Do not assume behaviour that the documentation does not state: mark it `Verify`, confirm it on the running instance and record what was observed.
- Tools are fixed: pytest with requests for the API suite; Playwright for Java with Maven and JUnit 5 for the UI suite. Anything else (Allure, AssertJ, Lombok, Selenium, Jackson) needs the owner's yes first.
- Tests own their data: a unique name prefix, cleanup after the test, no dependence on another test. No secrets in code: both suites read one shared `.env` (template `.env.example`).
- Generated code must be reviewable and runnable. Every fix after a run goes into `agents/fixes-log.md` with the reason.
- Never claim hand-written work as agent-generated. Keep prompts in `agents/prompts.md`.
- Never delete data on the public demo.
- After each task: say what changed, how to run it, what passed and what failed.
