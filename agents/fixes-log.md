# Fixes log: agent output that needed correcting

Each entry: what the agent produced, what was wrong, what was changed and why. First run: 21 Dec 2026 on local InvenTree 1.7.7 (apiVersion 570), 204 tests, unedited: 127 failed, 77 passed (`automation/api/reports/first-run.txt`). Every failure in that run was in the tests, not the application. Fixes are listed below; Second run (after fixes 1 to 6): 11 failed, 193 passed (`reports/second-run.txt`); fixes 7 to 16 address those 11. Third run (after fixes 7 to 16): 3 failed, 201 passed (`reports/third-run.txt`); fixes 17 to 19 address those 3 (18 is an open finding, not a fix). Fifth run (after fixes 17 to 19 and the 13 new schema-driven tests): 219 passed, 0 failed (`reports/fifth-run.txt`); the race test passed only because the race went the other way. The evidence for the application's behaviour is the InvenTree 1.7.7 source (`part/api.py`, `part/serializers.py`), read on 21 Dec 2026.

| # | Date | File and test | What the agent produced | What was wrong (evidence) | Change made and why |
| --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-21 | `conftest.py` fixture `seq` (about 88 tests: every `make_part`, `make_category`, `make_location` user) | A name counter that restarts at 1 for every test | Records are only deleted at the end of the session, so from the second test on `<prefix>-part-1` already existed. The application correctly returned 400 `The fields name, IPN, revision must make a unique set` (63 tests) and `Duplicate names cannot exist under the same parent` (25 tests). | Counter is now session-wide (`itertools.count` in a session fixture). Test bug, application behaved correctly. |
| 2 | 2026-12-21 | `helpers.py` (new), `tests/test_parts_list.py`, `test_categories.py`, `test_extra.py`, `test_parts_crud.py` (28 tests) | Read `resp.json()["results"]` and `["count"]` on every list call | Without `limit`, `GET /api/part/` returns a bare JSON list, so `TypeError: list indices must be integers or slices, not str`. | Added `rows()` and `total()` that accept both the bare list and the paged object. Test bug. The observed behaviour is now asserted in `test_list_shape` (bare list without `limit`, paged object with it). |
| 3 | 2026-12-21 | `test_parts_list.py::test_list_shape` | `set(body)` on a response that is a list of dicts | `TypeError: cannot use 'dict' as a set element`. | Rewritten to assert the bare list and the paged object separately. Test bug. |
| 4 | 2026-12-21 | `test_parts_list.py` fixture `dataset`, `test_limit_offset_paging` | Dataset filtered by `^<session prefix>-` | Expected 3 matches, got 5: other modules also create parts whose IPN starts with the session prefix. | Dataset now uses its own prefix (`<prefix>L`). Test isolation bug. |
| 5 | 2026-12-21 | `test_categories.py::test_create_all_writable_fields`, `test_length_boundaries[icon]` | Icon value `fas fa-box`, and `zzz...` of 100 characters | Application returned 400 `_icon: Invalid icon format: fas fa-box, expected: pack:name:variant`. | Tests now send a valid icon (`ti:box:outline`) and build the length-boundary icon in the `pack:name:variant` form. Test data was wrong; manual cases API-CAT-03 and API-CAT-05 get the same correction. |
| 6 | 2026-12-21 | `test_validation.py::test_unicode_and_injection_strings_stored_as_text` | Expected `<script>alert(1)</script>` to be stored as text | Application returned 400 `description: Remove HTML tags from this value`. Unknown behaviour that was assumed. | Marked Verify. Plain text, quotes and SQL-like text must be stored unchanged; text containing `<` must be rejected with a field error on `description`; the outcome is recorded in `reports/observations.json`. |
| 7 | 2026-12-21 | `conftest.py` cleanup, `test_categories.py::test_delete_empty`, `test_delete_with_parts_and_children` | `DELETE /api/part/category/{id}/` with no body | Application returned 400. The endpoint validates a body with two required booleans, `delete_parts` and `delete_child_categories` (`CategoryDeleteSerializer`). The same defect meant the session cleanup never removed categories. | Both flags are sent (false). Test bug and cleanup bug. |
| 8 | 2026-12-21 | `test_categories.py::test_read_only_ignored[part_count]` | Compared the value on read with the value from the create response | `part_count` is absent (None) on create and 0 on read (it is an annotation added on read), so `0 == None` failed. | Now asserts the read-only field did not take the value that was sent. Test bug. |
| 9 | 2026-12-21 | `test_extra.py::test_created_after_before` | Expected `created_after=<today>` to include a part created today | `created_after` is `gt` and `created_before` is `lt` in `PartFilter`, so both are strict. Observed: empty result. | Same-day filter must exclude the part; yesterday and tomorrow must include it. Test assumption was wrong (Verify case now settled). |
| 10 | 2026-12-21 | `test_parts_crud.py::test_read_only_fields_present_after_create` | Required `category_name` on a part with no category | `category_name` has `source='category.name'`, so it is omitted when there is no category. | Part is created in a category. Test bug. |
| 11 | 2026-12-21 | `test_parts_list.py::test_category_null` | `category=null` expected to return only uncategorised parts | In 1.7.7 `filter_category` applies `null` only when `cascade=false`; with the default `cascade=true` it returns everything. Observed: all four parts returned. | Test now sends `cascade=false` and also asserts the default behaviour. Manual case API-LIST-09 to be corrected. Whether this is a defect is the owner's call; by design in the source. |
| 12 | 2026-12-21 | `test_parts_list.py::test_combined_filters_use_and` | Assumed only one dataset part is purchaseable | `purchaseable` defaults to true, so alpha and charlie also matched. | Dataset sets `purchaseable=False` explicitly on the other parts. Test data bug. |
| 13 | 2026-12-21 | `test_parts_list.py::test_ordering[-pk]`, `test_extra.py::test_exclude_id` | `ordering=pk` and `-pk` | `pk` is not in `ordering_fields` (it is `id`), so the parameter is ignored and the default `name` order applies. `pk` passed only because names happen to sort in creation order. | Tests use `id` and `-id`. Test bug that was hidden by a lucky pass. Manual case API-LIST-24 to be corrected. |
| 14 | 2026-12-21 | `test_relations.py::test_test_templates` | Created a test template without `description` | 400 `description: This field cannot be blank.` | `description` is sent. Test bug. |
| 15 | 2026-12-21 | `test_validation.py::test_read_only_fields_not_writable[starred]` | Treated `starred` as read-only | PATCH with `starred: true` subscribed the user and the next GET returned true. The detail endpoints handle `starred` explicitly. | Removed from the read-only list; new Verify test `test_starred_is_a_subscription_flag`. Manual case API-VAL-14 to be corrected. |
| 16 | 2026-12-21 | `test_categories.py::test_length_boundaries` | Failure message did not show the response body | 400 with no visible cause. | Failure message now prints the body. This is what exposed fixes 17 and 19. |
| 17 | 2026-12-21 | `test_categories.py::test_length_boundaries[at-limit-name-100]` | Category named `z` x 100 | 400 `Duplicate names cannot exist under the same parent`: the record from the second run was never removed because the cleanup bug in fix 7 stopped it deleting categories. | Name is now unique and exactly the requested length; `scripts/cleanup_leftovers.py` removes records left by earlier runs on the local instance. Test and cleanup bug. |
| 18 | 2026-12-21 | `test_extra.py::test_parallel_duplicate_creates` (API-EDGE-13) | Expected one 201 and one 400 for two simultaneous identical creates | Observed `[201, 500]`: the losing request got a 500 Server Error. **Open finding, test deliberately left in place** on the owner's decision (D-050); not a test bug. It is intermittent: `[201, 500]` in runs 3 and 4, `[201, 400]` in run 5 (all 219 tests passed that time). | None. |
| 19 | 2026-12-21 | `test_categories.py::test_length_boundaries[at-limit-icon-100]` | 100-character icon in the `pack:name:variant` form | 400 `_icon: Invalid icon name: aaaa...`: the name is checked against the real icon packs, so the 100-character limit cannot be reached with a valid icon. | Icon removed from the length test; new `test_icon_is_validated_against_the_icon_set` covers valid, unknown-name, wrong-format and over-length icons. Test assumption was wrong. |
| 20 | 2026-12-21 | `test_auth_and_edge.py::test_unsupported_method` (API-EDGE-09) | Marked `readonly` and expected 404 or 405 for `DELETE /api/part/` | First demo run (user `reader`): 403. The permission check runs before the method check, so a view-only user never reaches the 405. More importantly, a DELETE request had been labelled safe for the public demo. | `readonly` marker removed so the demo skips it; it still runs locally (405 for the admin). Test bug and unsafe marker. |

## UI suite fixes

| # | Date | File and test | What the agent produced | What was wrong (evidence) | Change made and why |
| --- | --- | --- | --- | --- | --- |
| U-1 | 2026-12-21 | `pages/PartDetailPage.detailRow`, `PartDetailTests.partDetailsPanelShowsTheEnteredValues` (UI-DET-01) | Row locator built with `Pattern.quote(label)` | First run: 3 of 4 tests passed; this one failed with "element(s) not found" for the Name row. The locator text showed `\\QName\\E`: Java's quote syntax is not valid in the JavaScript regex that Playwright runs, so nothing matched | Pass the plain label (letters and spaces only) into the pattern; note added in the method comment |
| U-2 | Run 5: the first two tests failed with "Sign-in did not leave the login page" (20 s timeout waiting for the page load event); later tests in the same run signed in fine, so credentials were correct. | The sign-in wait also waited for the single-page app's "load" event, which was slow on the first sign-in. | `LoginPage.signIn` now waits for the URL to leave /login without waiting for load, and allows 45 s. |
| U-3 | Run 5: `UI-DET-22` failed, "Element is outside of the viewport", when clicking `part-revision-select`. | The aria-label sits on the select widget's tiny hidden input, not on the visible box. | The test focuses that input and opens the list with the ArrowDown key. |
| U-4 | Run 5: `UI-ATT-19` expected "YES" but the page text is "Yes". | The page styles the text as upper case; the real text is "Yes". | The assertion ignores case. (Same reason `QA_ADMIN` showed upper-case earlier.) |
| U-5 | Run 6: `UI-REV-01` failed, "a new part must open": the test took the id from the URL while the browser was still on the original part. | The URL check matched the page already open. | The test now waits for a part page with a different id. |
| U-6 | Run 6: `UI-REV-03` and flow A errored: "Expected a JsonObject but was a JsonArray". | `POST /api/stock/` answers with a list of the created items, not one object. | `ApiClient` reads either form and returns the first item's id. |
| U-7 | Run 6: `UI-DET-22` found 1 option, not 2. | The selector shows the open revision as its value and lists only the other revisions. | The test expects one option (the other revision). The manual case wording is updated. |
| U-8 | Run 6: flow C failed on "No results found" (strict mode, two matches). | A hidden category picker in the same dialog also contains that text. | The check is scoped to the open select list. |
| U-9 | Run 6 review: `UI-REV-07` passed although the screen accepts the loop (confirmed by hand). | The form was checked a moment after submit, before the server answered, so it looked still open. | A 2 second wait before the check, here and in `UI-UOM-03`, which had the same weakness. `UI-REV-07` should now fail, as expected (finding F-2). |
| U-10 | Run 7: `UI-REV-01` failed on strict mode: two rows start with "Revision" ("Revision of ..." and "Revision B"). | The row filter matched both rows. | The test looks for the row "Revision B" only. |

## Stability record (local InvenTree 1.7.7, full suite, 219 tests, run back to back)

| Run | Result | Failed test |
| --- | --- | --- |
| Fifth run | 219 passed | none |
| Batch A, run 1 | 219 passed | none |
| Batch A, run 2 | 219 passed | none |
| Batch A, run 3 | 1 failed, 218 passed | `test_parallel_duplicate_creates` (API-EDGE-13) |
| Batch B, run 1 | 1 failed, 218 passed | `test_parallel_duplicate_creates` (API-EDGE-13) |
| Batch B, run 2 | 219 passed | none |
| Batch B, run 3 | 1 failed, 218 passed | `test_parallel_duplicate_creates` (API-EDGE-13) |

The other 218 tests passed in every one of these runs. The only failing test is the parallel-create race: the application returns a 500 for the losing request in about half of the runs (and a clean 400 in the others). That is an application behaviour that depends on timing, kept visible on purpose (D-050). No test was edited to hide it.


## Demo record (public demo, read-only subset, user `reader`)

`INVENTREE_TARGET=demo pytest -m readonly`: 19 passed, 1 skipped (the view-only permission test needs the local `qa_viewer`), 0 failed, 199 deselected. Earlier attempts the same day are not counted: the first ran against the local instance because the env file path was wrong (script fixed), the second sent a leftover local viewer login to the demo (script now clears all `INVENTREE_*` variables first), the third exposed the unsafe `readonly` label on a DELETE test (fix 20).

## UI suite: stability record

`scripts/run-ui-three.sh` runs the whole UI suite three times in a row on the local instance (InvenTree 1.7.7) and writes `automation/ui/reports/stab-1.txt` to `stab-3.txt` and `three-runs.txt`.

| Run | Tests | Failures | Note |
| --- | --- | --- | --- |
| 1 | 41 | 2 | UI-REV-07 and UI-REV-13: the instance accepts the invalid input (findings F-2, F-3); this run predates the removal of those two tests |
| 2 | 41 | 2 | Same two |
| 3 | 39 | 0 | After the owner's instruction to remove failing tests (D-059) |

The other 39 tests passed in all three runs. Removed tests stay as manual cases (`docs/findings.md`).
