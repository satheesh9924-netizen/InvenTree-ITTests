# Prompts

Every prompt that drove the agent is recorded here, in the order used. Wording is cleaned for spelling and clarity; meaning is unchanged.

## How these prompts were used (read first)

The UI and API manual cases and the first version of the API tests were drafted earlier in a separate Claude chat session from the InvenTree documentation, and had **never been run** when this phase began. The prompts below describe that drafting. All running, exploring the screens, writing the Playwright UI suite and fixing failures happened afterwards, with the same assistant, on a real InvenTree 1.7.7 instance. Every correction is in `fixes-log.md`.

## PH0-01: Task intake (21 Dec 2026)

> Summarise the InvenTree automation task first, then draft the plan. We should be able to show a running test suite with all the brief's requirements. Check each instruction and follow it. Do not assume anything; ask me first for any tool, language or technology to be used. Cover every line they asked in the assessment brief.

Output: task summary and plan (`tracking/plan.md`), then questions to the engineer about tools. Answers are recorded in `tracking/decision-log.md` (D-035 to D-042).

## PH1-01: Requirements ingestion for Phase 1 (21 Dec 2026)

> Ingest the requirements from the InvenTree Parts documentation, including the sub-pages: Part Views, Part Parameters, Part Templates, Part Revisions, Creating a Part, and the pages for virtual, trackable, test, consumable, units and data import. For each page list every rule, constraint, setting and visibility condition. Do not summarise away details. List what each page does not say.

Output: documentation digest (kept in the agent session) and the list of documentation gaps at the top of `test-cases/ui-manual-tests.md`.

## PH1-02: UI manual test case generation (21 Dec 2026)

> Using the digest, generate a comprehensive set of UI manual test cases covering at minimum: part creation (manual entry and import flows); the part detail view with all tabs (Stock, BOM, Allocated, Build Orders, Parameters, Variants, Revisions, Attachments, Related Parts, Test Templates); part categories (hierarchy, filtering, parametric tables); the attributes Virtual, Template, Assembly, Component, Trackable, Purchaseable, Salable and Active/Inactive; units of measure; part revisions (creation, circular references, unique codes, template restrictions); and negative and boundary scenarios (duplicate IPN, inactive part restrictions, revision-of-revision prevention). Use the case format in the system instructions. Where the documentation is silent, mark the case Verify.

Output: `test-cases/ui-manual-tests.md`.

## PH2-01: API specification analysis (21 Dec 2026)

> Ingest the Part API schema from https://docs.inventree.org/en/stable/api/schema/part/. List every endpoint, every query parameter of the Parts list, and every field of the Part and Part Category objects with type, required, maximum length, nullable and read-only. Record what the page does not say.

Output: schema digest (kept in the agent session) and the gaps list at the top of `test-cases/api-manual-tests.md`.

## PH2-02: API manual test case generation (21 Dec 2026)

> Generate API manual test cases covering: CRUD on Parts and Part Categories; filtering, pagination and search on the Parts list endpoint; field-level validation (required fields, maximum lengths, nullable constraints, read-only fields); relational integrity (category assignment, default locations, supplier linkage); and edge cases (invalid payloads, unauthorised access, conflict scenarios). Use the case format in the system instructions; mark the Auto column so that parametrised cases are visible; where the schema is silent, mark the case Verify.

Output: `test-cases/api-manual-tests.md`.

## PH2-03: API automation generation (21 Dec 2026)

> Using the API manual cases, generate pytest + requests automation in `automation/api`. Credentials only from environment variables; exchange them for a token. Positive, negative and boundary cases; assert on status code, response fields and business rules; parametrise attribute flags, length boundaries, filters and invalid values. Mark each test with the manual case ID. For cases where the schema is silent (Verify), record the observed result instead of assuming one. Only the read-only tests may run against the public demo. Do not automate a case whose request shape is not in the schema; list it as manual only with the reason.

Output: `automation/api/` (conftest.py, tests/, requirements.txt, pytest.ini, .env.example, README.md).
