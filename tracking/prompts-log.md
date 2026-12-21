# Prompt Log

Instructions given to the AI assistant while building this repository, edited for spelling and clarity; intent unchanged. Only instructions with technical content are listed. Each entry links to the decisions it produced (see `decision-log.md`).

| ID | Date | Prompt | Decisions |
| --- | --- | --- | --- |
| P-018 | 21 Dec 2026 | Move to the InvenTree automation task. Summarise it first, then draft the plan. We must be able to show a running test suite with all their requirements. Check each instruction and follow it. Assume nothing; ask before choosing any tool, language or technology. Cover every line of the assessment brief. | D-034 |
| P-019 | 21 Dec 2026 | Answers to tool questions: Claude Code; pytest and requests for API; Playwright with Java for UI; local Docker and the public demo. | D-035 to D-038 |
| P-020 | 21 Dec 2026 | Answers: Markdown test cases; Maven with JUnit 5; video flow decided after Phase 1; extras are HTML reports, a CI workflow and a coverage map. | D-039 to D-042 |
| P-021 | 21 Dec 2026 | Claude Code is installed. For the Java version, use the best one; for reports, "fine". | D-043, D-044 |
| P-022 | 21 Dec 2026 | (Agent step) Ingest the Parts documentation and write the Phase 1 UI manual test cases. | D-045 |
| P-023 | 21 Dec 2026 | Go to the next phase: API specification analysis and API manual test cases. | D-046 |
| P-024 | 21 Dec 2026 | Authentication: environment variables. Run only read-only cases against the demo. | D-047, D-048 |
| P-025 | 21 Dec 2026 | (Agent step) Generate the API automation from the API manual cases. | D-049 |
| P-026 | 21 Dec 2026 | Use Gson for JSON, use the existing build setup, add test ids if possible (stock InvenTree has none, so locators use roles and labels), cap UI automation at 45 cases. | D-051 to D-055 |
| P-027 | 21 Dec 2026 | Use your own judgement wherever possible; ask only what cannot be answered. | D-056 |
| P-028 | 21 Dec 2026 | Run all batches together instead of one batch per run; fix every failure in the next run. | D-057, D-058 |
| P-029 | 21 Dec 2026 | If a test keeps failing, remove it; wrap up as early as possible. | D-059 |
| P-030 | 21 Dec 2026 | (Agent step) Write the coverage map, CI file, README, agent notes and the video runbook; close the tracking files. | D-060 |
