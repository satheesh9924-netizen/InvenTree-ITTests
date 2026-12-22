# Findings on InvenTree 1.7.7 (local Docker instance)

Behaviour that differs from what the assessment brief or the manual cases expect. F-1 is reproduced by an automated API test that stays failing. F-2 and F-3 were reproduced by hand on the screen and through the API; their automated UI checks were removed at the owner's request (D-059) so that the UI suite is green, and the manual cases remain the record.

| ID | Where | Expected | Observed on 1.7.7 | Evidence |
|---|---|---|---|---|
| F-1 | API-EDGE-13 | Two identical part creates sent at the same moment: one succeeds and the other is refused cleanly (400). | Intermittent: in 3 of 6 repeat runs the second request returned 500 (`IntegrityError`), in the others 400. The server log shows `duplicate key value violates unique constraint "unique_part"` (name, IPN, revision) on `POST /api/part/`: both requests passed the application's duplicate check, the database refused the second, and the error was not converted to a 400. No duplicate row is stored. | `automation/api`, `test_parallel_duplicate_creates` (the failure message carries the 500 body); server log excerpt below; `agents/fixes-log.md` |
| F-2 | UI-REV-07 | Setting a part's "Revision Of" to one of its own revisions (A to B when B is a revision of A) is refused. | Accepted through the Edit form and through the API (`PATCH /api/part/<id>/`); A and B then point at each other, so a loop exists. | Reproduced by hand (Edit form, then `PATCH /api/part/<id>/`); manual case UI-REV-07 |
| F-3 | UI-REV-13 and UI-NEG-11 | Creating C as a revision of B (itself a revision of A) is refused. | Accepted; C is created with Revision Of = B. | Reproduced by hand (Duplicate Part form); manual cases UI-REV-13 and UI-NEG-11 |
| F-4 | API-LIST-11 | An invalid regular expression in a filter is refused with a validation error (400), as `category=abc` is. | `GET /api/part/?name_regex=%5B` (an unbalanced `[`) returns **500**; the server log reports `invalid regular expression: brackets [] not balanced`. Deterministic: one request, no other filters. The generated test in `video/live/` reports the same for `IPN_regex=[`. | Reproduced with a single `curl` request; `video/live/test_parts_list_generated.py` |

Not findings, for the record: a part cannot be a revision of itself (refused with "Part cannot be a revision of itself"), and a duplicate name, IPN and revision combination is refused ("must make a unique set").

## Inactive parts: what the screen hides but the API accepts

Observed on 1.7.7. The user interface does not offer an inactive part in the bill of materials picker or in the purchase order line picker (`FlowTests.flowC_inactivePartIsKeptButCannotBeChosen`, which passes). The API does not apply the same rule: `POST /api/bom/`, `POST /api/stock/` and `POST /api/order/po-line/` all returned 201 for an inactive part. The stock form is also still offered on an inactive part's page. These were observed once during exploration and are not asserted by a test; they are candidates for API cases if wanted.

## F-1 evidence: server log (InvenTree 1.7.7, Docker, 21 Dec 2026)

```
[error] duplicate key value violates unique constraint "unique_part"
DETAIL:  Key (name, "IPN", revision)=(QA9552fa97-race-1, , A) already exists.
POST /api/part/  201      <- first request
POST /api/part/  500      <- second request (response body: {"error":"IntegrityError", ...})
```

Six repeat runs of the one test: 3 returned `[201, 500]`, 3 returned `[201, 400]` (the test passed). Expected: the second request always gets a 400 with a validation message, as a sequential duplicate does.
