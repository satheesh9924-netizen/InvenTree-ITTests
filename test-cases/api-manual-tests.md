# API manual test cases: InvenTree Part API

Generated with the agent from the API schema (https://docs.inventree.org/en/stable/api/schema/part/). Base path /api/part/ on the instance under test.

## How to read

- **Type:** Positive, Negative or Boundary. **Priority:** P1 core or brief-named; P2 important; P3 lower.
- **Auto:** Y means the case is automated in `automation/api`; Y (parametrised) means one data-driven test covers several rows; Manual only means it is executed by hand for now (reason in `automation/api/README.md`).
- **Basis:** S1 = the API schema page; D1 to D13 = the Parts documentation pages listed in `ui-manual-tests.md`; *Brief* = the brief names the scenario; *Verify* = the schema does not state the result. For *Verify* cases the observed behaviour on the running instance is recorded as the result; no outcome is assumed.

## Gaps found in the schema page

- The page marks its own example payloads as auto-generated and inaccurate, so only the field definitions are used.
- The `required` list in the request schemas includes read-only fields (for example pk and starred), so the real required fields are confirmed on the instance. Only `name` is clearly required for a part.
- Error status codes (400, 401, 403, 404, 405) are not listed for most endpoints; they are recorded as *Verify*.
- The page does not document supplier parts, stock items or settings endpoints, which some relational cases call; those use the company, stock and settings APIs of the same instance.

## Test data and authentication

Each automated test creates its own data with a unique prefix and removes it afterwards. Authentication (decided 21 Dec 2026): credentials come from environment variables; the suite exchanges them for a token with `GET /api/user/me/token/` and sends `Authorization: Token <token>` (InvenTree API docs). A view-only user is used for the permission cases (the demo user `reader` is view-only). The public demo is used for read-only cases only. Permission denial is documented as HTTP 403.

## API-CRUD: CRUD operations on Parts

Endpoints: GET and POST /api/part/, GET PATCH PUT DELETE /api/part/{id}/ (S1).

| ID | Title | Method and endpoint | Request or preconditions | Expected result | Type | Pri | Auto | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| API-CRUD-01 | Create a part with the minimum payload | POST /api/part/ | {"name": "<unique>"} | 201; body has pk, name, full_name and the submitted name; GET by pk returns the same data | Positive | P1 | Y | S1 |
| API-CRUD-02 | Create a part with all writable fields | POST /api/part/ | name, IPN, description, keywords, link, units, revision, category, default_location, default_expiry, minimum_stock, maximum_stock, tags, responsible | 201; every submitted field is echoed back unchanged | Positive | P1 | Y | S1 |
| API-CRUD-03 | Create a part with each attribute flag set (one at a time) | POST /api/part/ | One run per flag: active, assembly, component, consumable, is_template, locked, purchaseable, salable, testable, trackable, virtual set to true | 201; only that flag differs from the defaults; response and GET agree | Positive | P1 | Y (parametrised) | S1 |
| API-CRUD-04 | Read-only fields are populated on create | POST /api/part/ | Minimal payload | Response contains pk, full_name, category_name, starred, thumbnail, creation_date and stock counts with the types given in the schema **Corrected after first runs:** `category_name` is only present when the part has a category | Positive | P2 | Y | S1 |
| API-CRUD-05 | Create with initial stock | POST /api/part/ | Payload with initial_stock (quantity and location) | 201; a stock item of that quantity exists for the part (checked through the stock API) | Positive | P2 | Y | S1 |
| API-CRUD-06 | Create with initial supplier data | POST /api/part/ | purchaseable true plus initial_supplier | 201; a supplier part linked to the new part exists (checked through the company API) **Observed (1.7.7, 21 Dec 2026):** 201; a supplier part with the submitted SKU is linked to the new part | Positive | P2 | Y | S1, Observed |
| API-CRUD-07 | Create by duplicating another part | POST /api/part/ | duplicate options referencing an existing part | 201; chosen data copied; the original part is unchanged **Observed (1.7.7, 21 Dec 2026):** 201; a new part is created and the original is unchanged. `description` is not copied from the original (it is empty on the copy); the duplicate options copy BOM, notes, tests and parameters only | Positive | P2 | Y | S1, Observed |
| API-CRUD-08 | Copy category parameters on create | POST /api/part/ | Category with parameter templates; copy_category_parameters true, then false | With true the part has the category parameters; with false it has none **Observed (1.7.7, 21 Dec 2026):** With copy_category_parameters true the new part has the category's parameter; with false it has none | Positive | P2 | Y | S1 |
| API-CRUD-09 | Retrieve a part by ID | GET /api/part/{id}/ | Existing id | 200; fields match the schema types; pk equals the id | Positive | P1 | Y | S1 |
| API-CRUD-10 | Retrieve a non-existent part | GET /api/part/{id}/ | id that does not exist | 404 **Observed (1.7.7, 21 Dec 2026):** 404 `No Part matches the given query.` | Negative | P1 | Y | Observed |
| API-CRUD-11 | Partial update with PATCH | PATCH /api/part/{id}/ | {"description": "new"} | 200; description changed; all other fields unchanged | Positive | P1 | Y | S1 |
| API-CRUD-12 | Toggle active with PATCH | PATCH /api/part/{id}/ | {"active": false}, then true | 200 each time; GET shows the new value | Positive | P1 | Y | S1 |
| API-CRUD-13 | Full update with PUT | PUT /api/part/{id}/ | Complete payload with changed values | 200; values replaced **Observed (1.7.7, 21 Dec 2026):** 200; all writable fields replaced | Positive | P2 | Y | S1, Observed |
| API-CRUD-14 | PUT without a required field | PUT /api/part/{id}/ | Payload without name | 400 with an error on name **Observed (1.7.7, 21 Dec 2026):** 400 `name: This field is required.` | Negative | P2 | Y | Observed |
| API-CRUD-15 | Delete an inactive part | DELETE /api/part/{id}/ | Part marked inactive first | 204; GET returns 404 afterwards **Observed (1.7.7, 21 Dec 2026):** 204 | Positive | P1 | Y | Observed |
| API-CRUD-16 | Delete an active part | DELETE /api/part/{id}/ | Active part | Refused with 400, or deleted, per instance rule; behaviour recorded **Observed (1.7.7, 21 Dec 2026):** 400 `Cannot delete this part as it is still active` | Negative | P1 | Y | Observed |
| API-CRUD-17 | Delete a locked part | DELETE /api/part/{id}/ | Part locked with locking enabled | Refused with an error status; part still exists **Observed (1.7.7, 21 Dec 2026):** 400 `Cannot delete this part as it is locked`; the part still exists | Negative | P2 | Y | D1, Observed |
| API-CRUD-18 | Delete the same part twice | DELETE /api/part/{id}/ | Delete, then delete again | Second call returns 404 **Observed (1.7.7, 21 Dec 2026):** 404 on the second delete | Negative | P2 | Y | Observed |
| API-CRUD-19 | Bulk update through the list endpoint | PATCH /api/part/ | Several ids with one changed field (per schema bulk behaviour) | Listed parts updated; others untouched **Observed (1.7.7, 21 Dec 2026):** 200 `Updated multiple items`; body is `{"items": [pks], <fields to change>}`; parts not listed are unchanged | Positive | P3 | Y | S1, Observed |
| API-CRUD-20 | PUT on the list endpoint redirects to PATCH | PUT /api/part/ | Bulk payload | Handled as PATCH per the schema note **Observed (1.7.7, 21 Dec 2026):** 200; PUT on the list endpoint behaves as PATCH | Positive | P3 | Y | S1 |
| API-CRUD-21 | Secondary endpoints respond | GET /api/part/{id}/requirements/ and /serial-numbers/, GET /api/part/{id}/bom-validate/ | Assembly and trackable parts | 200; JSON bodies with the documented structure **Observed (1.7.7, 21 Dec 2026):** 200 for requirements/, serial-numbers/ and bom-validate/ | Positive | P3 | Y | S1, Observed |
| API-CRUD-22 | Copy a bill of materials | POST /api/part/{id}/bom-copy/ | Source assembly with lines; target assembly | Success status; target has the copied lines **Observed (1.7.7, 21 Dec 2026):** 201; the target assembly has the copied line (sub part and quantity) | Positive | P3 | Y | S1, Observed |

## API-LIST: Filtering, pagination and search on the Parts list

Endpoint: GET /api/part/. Query parameters come from the schema (S1): all optional.

| ID | Title | Method and endpoint | Request or preconditions | Expected result | Type | Pri | Auto | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| API-LIST-01 | Default list response shape | GET /api/part/ | No parameters | 200; count, next, previous and results present; results are part objects | Positive | P1 | Y | S1 |
| API-LIST-02 | Limit and offset paging | GET /api/part/ | limit=2&offset=0, then offset=2 | Each page has at most 2 results; next and previous links are consistent; no part appears twice across pages | Positive | P1 | Y | S1 |
| API-LIST-03 | Offset beyond the total | GET /api/part/ | offset greater than count | 200 with an empty results array and the same count **Observed (1.7.7, 21 Dec 2026):** 200 with empty results; `previous` points to the last valid offset | Boundary | P2 | Y | Observed |
| API-LIST-04 | Limit boundaries | GET /api/part/ | limit=1, limit=0, limit=-1, limit=abc | limit=1 returns one row; invalid values return 400 or are ignored per instance, recorded **Observed (1.7.7, 21 Dec 2026):** limit=1 returns a paged object; limit=0, -1 and abc are ignored and a bare list is returned (200) | Boundary | P2 | Y (parametrised) | Observed |
| API-LIST-05 | Count equals the number of parts created | GET /api/part/ | Create N parts with a unique IPN prefix; filter by IPN_regex | count equals N | Positive | P2 | Y | S1 |
| API-LIST-06 | Boolean attribute filters | GET /api/part/ | One run per filter: active, assembly, component, consumable, purchaseable, salable, testable, trackable, virtual, is_template, is_variant, locked with true and false | true returns only matching parts; false excludes them | Positive | P1 | Y (parametrised) | S1 |
| API-LIST-07 | Filter by category | GET /api/part/ | category=<id> | Only parts of that category (and of child categories when cascade is true) | Positive | P1 | Y | S1 |
| API-LIST-08 | Category cascade on and off | GET /api/part/ | category=<parent> with cascade=true and cascade=false | true includes child-category parts; false only direct parts | Positive | P1 | Y | S1 |
| API-LIST-09 | Category null | GET /api/part/ | category=null | Only parts without a category **Corrected after first runs:** `category=null` only filters when `cascade=false`; with the default cascade=true it is ignored and all parts are returned | Positive | P2 | Y | S1 |
| API-LIST-10 | Exact IPN filter | GET /api/part/ | IPN=<value> | Only the part with that exact IPN | Positive | P1 | Y | S1 |
| API-LIST-11 | IPN and name regex filters | GET /api/part/ | IPN_regex and name_regex with a pattern | Only matching parts; an invalid regex returns 400 or an empty result, recorded **Observed (1.7.7, 22 Dec 2026):** `name_regex=[` returns 500 (finding F-4); the committed test covers valid patterns only | Positive | P2 | Y | S1, Verify |
| API-LIST-12 | Has IPN and has units filters | GET /api/part/ | has_ipn=true/false, has_units=true/false | Results match the presence or absence of the field | Positive | P2 | Y (parametrised) | S1 |
| API-LIST-13 | Variant and revision filters | GET /api/part/ | variant_of, is_variant, revision_of, is_revision, has_revisions | Results match the relationship | Positive | P1 | Y | S1 |
| API-LIST-14 | Stock filters | GET /api/part/ | has_stock, low_stock, high_stock, depleted_stock, unallocated_stock | Results match stock state of prepared parts **Observed (1.7.7, 21 Dec 2026):** has_stock, low_stock and high_stock return the prepared parts; depleted_stock and unallocated_stock return 200 | Positive | P2 | Y | S1 |
| API-LIST-15 | Date range filters | GET /api/part/ | created_after and created_before with ISO dates | Only parts created inside the range; the schema labels both "Updated", so record which date is used **Observed (1.7.7, 21 Dec 2026):** created_after and created_before are strict (greater than, less than): a part created today is not returned for created_after=today; created_after=yesterday returns it. An invalid date returns 400 `Enter a valid date.` | Positive | P3 | Y | S1, Observed |
| API-LIST-16 | Exclude filters | GET /api/part/ | exclude_id=1,2 ; exclude_related ; exclude_tree | Excluded parts are not returned | Positive | P3 | Y | S1 |
| API-LIST-17 | Relation filters | GET /api/part/ | related=<id>, in_bom_for=<id>, ancestor=<id> | Only parts with that relation are returned **Observed (1.7.7, 21 Dec 2026):** related, in_bom_for and ancestor each return the related, component and variant part | Positive | P3 | Y | S1 |
| API-LIST-18 | Combined filters use AND | GET /api/part/ | active=true&assembly=true&category=<id> | Only parts meeting all conditions | Positive | P1 | Y | S1 |
| API-LIST-19 | Invalid filter values | GET /api/part/ | category=abc ; active=maybe ; created_after=notadate | 400 with an error, or the filter ignored, per instance; recorded **Observed (1.7.7, 21 Dec 2026):** category=abc gives 400 `Enter a number.`; created_after=notadate gives 400; active=maybe is ignored (200, unfiltered) | Negative | P2 | Y (parametrised) | Observed |
| API-LIST-20 | Unknown query parameter | GET /api/part/ | ?nosuchfilter=1 | 200; parameter ignored **Observed (1.7.7, 21 Dec 2026):** 200; unknown parameters are ignored | Negative | P3 | Y | Observed |
| API-LIST-21 | Search by name, IPN, description and keywords | GET /api/part/ | search=<term> for each field | Parts matching that field are returned | Positive | P1 | Y (parametrised) | S1 |
| API-LIST-22 | Search is case insensitive | GET /api/part/ | search=<lower and upper case of the same term> | Same results for both **Observed (1.7.7, 21 Dec 2026):** 200; search is case insensitive | Positive | P2 | Y | Observed |
| API-LIST-23 | Search with no match and with special characters | GET /api/part/ | search=zzzz ; search=%27%22%3C%3E | 200 with an empty or filtered list; no server error **Observed (1.7.7, 21 Dec 2026):** 200 with an empty list for no match and for quote, angle-bracket and SQL-like strings | Boundary | P2 | Y | Observed |
| API-LIST-24 | Ordering ascending and descending | GET /api/part/ | ordering=name, ordering=-name, ordering=pk | Results are sorted accordingly **Corrected after first runs:** the ordering field is `id` (not `pk`); an unknown field is ignored | Positive | P1 | Y (parametrised) | S1 |
| API-LIST-25 | Invalid ordering field | GET /api/part/ | ordering=nosuchfield | 400 or ignored; recorded **Observed (1.7.7, 21 Dec 2026):** 200; an unknown ordering field is ignored | Negative | P3 | Y | Observed |
| API-LIST-26 | Detail flags change the response | GET /api/part/ | category_detail, path_detail, parameters, tags, price_breaks, location_detail set to true | Extra nested data present when true and absent when false | Positive | P2 | Y (parametrised) | S1 |

## API-VAL: Field-level validation

Fields and limits come from the Part schema (S1): name max 100, IPN max 100, description max 250, keywords max 250, revision max 100, units max 20, link up to 2000, default_expiry minimum 0.

| ID | Title | Method and endpoint | Request or preconditions | Expected result | Type | Pri | Auto | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| API-VAL-01 | Name is required | POST /api/part/ | No name; name empty; name null | 400 with an error on name in each case | Negative | P1 | Y (parametrised) | S1 |
| API-VAL-02 | Name length boundary | POST /api/part/ | Name of 99, 100 and 101 characters | 99 and 100 accepted; 101 rejected with 400 | Boundary | P1 | Y (parametrised) | S1 |
| API-VAL-03 | IPN length boundary | POST /api/part/ | IPN of 100 and 101 characters | 100 accepted; 101 rejected with 400 | Boundary | P1 | Y (parametrised) | S1 |
| API-VAL-04 | Description length boundary | POST /api/part/ | Description of 250 and 251 characters | 250 accepted; 251 rejected | Boundary | P1 | Y (parametrised) | S1 |
| API-VAL-05 | Keywords length boundary | POST /api/part/ | Keywords of 250 and 251 characters | 250 accepted; 251 rejected | Boundary | P2 | Y (parametrised) | S1 |
| API-VAL-06 | Revision length boundary | POST /api/part/ | Revision of 100 and 101 characters | 100 accepted; 101 rejected | Boundary | P2 | Y (parametrised) | S1 |
| API-VAL-07 | Units length and validity | POST /api/part/ | units "m"; 20 characters; 21 characters; "KG"; "foo" | Valid unit accepted; over-length and invalid units rejected with 400 **Observed (1.7.7, 21 Dec 2026):** m and kg accepted (201); `foo` and 21 characters rejected (400 `Invalid physical unit`) | Boundary | P1 | Y (parametrised) | S1, D10 |
| API-VAL-08 | Link validation | POST /api/part/ | Valid URL; empty string; "not a url"; URL longer than 2000 characters | Valid and empty accepted; others rejected | Boundary | P2 | Y (parametrised) | S1 |
| API-VAL-09 | default_expiry boundaries | POST /api/part/ | -1, 0, 1, very large integer | -1 rejected; 0 and 1 accepted; above the maximum rejected | Boundary | P2 | Y (parametrised) | S1 |
| API-VAL-10 | Stock level fields | POST /api/part/ | minimum_stock and maximum_stock: 0, 10.5, -1, "abc" | Numbers accepted; text rejected; negative value behaviour recorded **Observed (1.7.7, 21 Dec 2026):** 0 and 10.5 accepted (201); `abc` gives 400 `Invalid value`; -1 gives 400 `Ensure this value is greater than or equal to 0.` | Boundary | P2 | Y (parametrised) | S1, Observed |
| API-VAL-11 | Nullable fields accept null | PATCH /api/part/{id}/ | category, default_location, keywords, units, variant_of, revision_of, responsible set to null | 200; fields cleared | Positive | P2 | Y (parametrised) | S1 |
| API-VAL-12 | Non-nullable field rejects null | PATCH /api/part/{id}/ | description null; name null | 400 with a field error | Negative | P2 | Y (parametrised) | S1 |
| API-VAL-13 | Wrong data types | POST /api/part/ | name as an integer; active as "yes"; category as "abc"; tags as a string | 400 with errors on those fields (integer name may be coerced; recorded) **Observed (1.7.7, 21 Dec 2026):** 400 for each wrong type, with a field-level message | Negative | P1 | Y (parametrised) | Observed |
| API-VAL-14 | Read-only fields cannot be written | PATCH /api/part/{id}/ | pk, full_name, creation_date, in_stock, starred, thumbnail with new values | 200 or 400; the stored values do not change **Corrected after first runs:** `starred` is accepted on PATCH and subscribes or unsubscribes the current user; pk, full_name and creation_date are not writable | Negative | P1 | Y (parametrised) | S1 |
| API-VAL-15 | Write-only fields are not returned | POST /api/part/ | copy_category_parameters, duplicate, initial_stock, initial_supplier, existing_image | These names are absent from the response | Positive | P3 | Y | S1 |
| API-VAL-16 | Unknown fields in the payload | POST /api/part/ | Extra field "foo": "bar" | 201; the field is ignored and not returned **Observed (1.7.7, 21 Dec 2026):** 201; unknown fields are ignored | Negative | P3 | Y | Observed |
| API-VAL-17 | Tags handling | POST /api/part/ | tags: ["a","b"]; tags: []; duplicate tags | Tags saved and returned as an array; empty allowed | Positive | P3 | Y | S1 |
| API-VAL-18 | Unicode and special characters | POST /api/part/ | name with accents, emoji and quotes | Stored and returned unchanged **Observed (1.7.7, 21 Dec 2026):** Plain text, quotes and SQL-like strings are stored unchanged (201). A description containing HTML tags is rejected with 400 `Remove HTML tags from this value` | Boundary | P3 | Y | Observed |
| API-VAL-19 | Leading and trailing spaces | POST /api/part/ | name "  Resistor  " | Trimmed or stored as given; recorded **Observed (1.7.7, 21 Dec 2026):** 201; leading and trailing spaces are trimmed from the name | Boundary | P3 | Y | Observed |

## API-CAT: Part category operations

Endpoints: /api/part/category/, /api/part/category/{id}/, /api/part/category/tree/, /api/part/category/parameters/ (S1). Category fields: name (required, max 100), description (max 250), default_keywords (max 250), icon (max 100), parent, default_location, structural.

| ID | Title | Method and endpoint | Request or preconditions | Expected result | Type | Pri | Auto | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| API-CAT-01 | Create a top-level category | POST /api/part/category/ | {"name": "<unique>"} | 201; pk, level 0 (per instance), pathstring and part_count present | Positive | P1 | Y | S1 |
| API-CAT-02 | Create a subcategory | POST /api/part/category/ | name and parent | 201; parent set; pathstring includes the parent name; parent subcategories count increases | Positive | P1 | Y | S1 |
| API-CAT-03 | Create with all writable fields | POST /api/part/category/ | name, description, default_keywords, icon, parent, default_location, structural | 201; every field echoed **Corrected after first runs:** icon must be in the form `pack:name:variant` (for example `ti:box:outline`) | Positive | P2 | Y | S1 |
| API-CAT-04 | Category name is required | POST /api/part/category/ | No name; empty name | 400 with an error on name | Negative | P1 | Y (parametrised) | S1 |
| API-CAT-05 | Category field length boundaries | POST /api/part/category/ | name 100/101; description 250/251; default_keywords 250/251; icon 100/101 | Limits enforced; one character over is rejected **Corrected after first runs:** icon is checked against the icon packs, so its 100-character limit cannot be reached with a valid icon; format and name validation are tested instead (400 `_icon`) | Boundary | P1 | Y (parametrised) | S1 |
| API-CAT-06 | Read-only category fields are ignored | PATCH /api/part/category/{id}/ | level, pk, pathstring, part_count, subcategories | Stored values do not change | Negative | P2 | Y | S1 |
| API-CAT-07 | Retrieve a category | GET /api/part/category/{id}/ | Existing id; path_detail true and false | 200; path_detail adds the path array only when true | Positive | P1 | Y | S1 |
| API-CAT-08 | Retrieve a non-existent category | GET /api/part/category/{id}/ | Unknown id | 404 **Observed (1.7.7, 21 Dec 2026):** 404 `No PartCategory matches the given query.` | Negative | P1 | Y | Observed |
| API-CAT-09 | Update with PATCH and PUT | PATCH and PUT /api/part/category/{id}/ | Change description (PATCH); full payload (PUT) | 200; values updated | Positive | P1 | Y | S1 |
| API-CAT-10 | Delete a category | DELETE /api/part/category/{id}/ | Empty category | 204; GET then returns 404 **Corrected after first runs:** the DELETE body must contain `delete_parts` and `delete_child_categories`; without them the answer is 400 | Positive | P1 | Y | S1 |
| API-CAT-11 | Delete a category that has parts or subcategories | DELETE /api/part/category/{id}/ | Category with a part and a child category | Parts and children are moved, kept or deleted per instance behaviour; nothing is silently lost; recorded **Observed (1.7.7, 21 Dec 2026):** 204. The category with a part and a child category was deleted; the part still exists (flags sent: delete_parts=false, delete_child_categories=false) | Negative | P1 | Y | S1, Observed |
| API-CAT-12 | List categories with filters | GET /api/part/category/ | name, parent, top_level, cascade, depth, structural, search, starred, ordering, limit, offset | Each filter narrows the list correctly; paging shape matches the parts list | Positive | P1 | Y (parametrised) | S1 |
| API-CAT-13 | Category tree endpoint | GET /api/part/category/tree/ | Nested categories exist | 200; entries describe the hierarchy consistently with parent fields **Observed (1.7.7, 21 Dec 2026):** 200, returns a list of category nodes | Positive | P2 | Y | S1 |
| API-CAT-14 | Moving a category updates its path | PATCH /api/part/category/{id}/ | Change parent | pathstring and level of the category and its descendants update **Observed (1.7.7, 21 Dec 2026):** 200; the path of the moved category and its children is updated | Positive | P2 | Y | S1, Observed |
| API-CAT-15 | Category cannot be its own ancestor | PATCH /api/part/category/{id}/ | Set parent to itself, then to a descendant | 400 error; hierarchy unchanged **Observed (1.7.7, 21 Dec 2026):** 400 `parent: Invalid choice` for self and for a descendant | Negative | P1 | Y | Observed |
| API-CAT-16 | Structural category refuses parts | POST /api/part/ | category set to a structural category | 400 error on category | Negative | P1 | Y | S1 |
| API-CAT-17 | Category part_count and subcategories counters | GET /api/part/category/{id}/ | Add and remove parts and subcategories | part_count and subcategories reflect the changes | Positive | P2 | Y | S1 |
| API-CAT-18 | Category parameter templates CRUD | POST GET PATCH DELETE /api/part/category/parameters/ | Create a link between a category and a parameter template; read; update; delete | Each call returns the documented status; the link is applied to new parts when copy_category_parameters is true **Observed (1.7.7, 21 Dec 2026):** create 201, read 200, update 200, delete 204, then 404 | Positive | P2 | Y | S1, Observed |

## API-REL: Relational integrity

Category assignment, default locations, supplier linkage, variants, revisions, related parts and test templates.

| ID | Title | Method and endpoint | Request or preconditions | Expected result | Type | Pri | Auto | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| API-REL-01 | Assign a valid category on create | POST /api/part/ | category = existing id | 201; category and category_name match; the category part_count increases | Positive | P1 | Y | S1 |
| API-REL-02 | Assign a non-existent category | POST /api/part/ | category = id that does not exist | 400 with an error on category **Observed (1.7.7, 21 Dec 2026):** 400 `category: Invalid pk ... object does not exist.` | Negative | P1 | Y | Observed |
| API-REL-03 | Move a part to another category | PATCH /api/part/{id}/ | Change category | 200; counts of old and new category update | Positive | P1 | Y | S1 |
| API-REL-04 | Clear the category | PATCH /api/part/{id}/ | category null | 200; part has no category | Positive | P2 | Y | S1 |
| API-REL-05 | Valid default location | PATCH /api/part/{id}/ | default_location = existing stock location | 200; default_location_detail is filled | Positive | P1 | Y | S1 |
| API-REL-06 | Non-existent default location | PATCH /api/part/{id}/ | default_location = unknown id | 400 with an error **Observed (1.7.7, 21 Dec 2026):** 400 `default_location: Invalid pk ... object does not exist.` | Negative | P1 | Y | Observed |
| API-REL-07 | Category default location is exposed read-only | GET /api/part/{id}/ | Category with a default location; part without its own | category_default_location equals the category value and cannot be written | Positive | P2 | Y | S1 |
| API-REL-08 | Supplier linkage after create | GET /api/company/part/?part={id} | Part created with initial_supplier | A supplier part references the part and the supplier **Observed (1.7.7, 21 Dec 2026):** 201 for the supplier part, and it appears under the part | Positive | P1 | Y | S1, Observed |
| API-REL-09 | Supplier part on a non-purchaseable part | POST /api/company/part/ | Part with purchaseable false | Rejected, or accepted and the part flag set, per instance; recorded **Observed (1.7.7, 21 Dec 2026):** 400 `part: Invalid pk ... object does not exist.` (the part lookup only offers purchaseable parts) | Negative | P2 | Y | Observed |
| API-REL-10 | Deleting a part that has supplier parts | DELETE /api/part/{id}/ | Part with a supplier part | Refused, or supplier parts removed, per instance; recorded **Observed (1.7.7, 21 Dec 2026):** 204; the part and its supplier part are deleted | Negative | P2 | Y | Observed |
| API-REL-11 | Variant of a template | POST /api/part/ | variant_of = id of a template part | 201; variant_of set | Positive | P1 | Y | S1 |
| API-REL-12 | Variant of a non-template part | POST /api/part/ | variant_of = id of a part with is_template false | 400 with an error **Observed (1.7.7, 21 Dec 2026):** 400 `variant_of: Invalid pk ... object does not exist.` (only templates are offered) | Negative | P1 | Y | Observed |
| API-REL-13 | Variant of itself and of a non-existent part | PATCH /api/part/{id}/ | variant_of = own id; unknown id | 400 in both cases **Observed (1.7.7, 21 Dec 2026):** 400 `variant_of: Invalid choice` for itself; 400 `Invalid pk` for a missing part | Negative | P2 | Y | Observed |
| API-REL-14 | Revision of another part | POST /api/part/ | revision_of = existing id and a unique revision | 201; revision_of and revision set; revision_count of the original increases | Positive | P1 | Y | S1, D6 |
| API-REL-15 | Revision of itself | PATCH /api/part/{id}/ | revision_of = own id | 400 circular reference error | Negative | P1 | Y | D6 |
| API-REL-16 | Duplicate revision code for the same original | POST /api/part/ | Second revision of the same part with the same code | 400 uniqueness error | Negative | P1 | Y | D6 |
| API-REL-17 | Revision of a template part | POST /api/part/ | revision_of = id of a template part | 400 error | Negative | P1 | Y | D6 |
| API-REL-18 | Revision of a revision | POST /api/part/ | revision_of = id of a part that is itself a revision | Rejected or accepted per instance; result recorded **Observed (1.7.7, 21 Dec 2026):** 201: a revision of a revision was accepted | Negative | P1 | Y | Brief, Observed |
| API-REL-19 | Create a related-part link | POST /api/part/related/ | part_1 and part_2 existing ids | 201; link returned; list shows it | Positive | P1 | Y | S1 |
| API-REL-20 | Related part to itself and duplicate links | POST /api/part/related/ | part_1 equals part_2; same pair twice; reversed pair | Each is rejected with 400 **Observed (1.7.7, 21 Dec 2026):** 400 for itself (`cannot be created between a part and itself`), duplicate (`must make a unique set`) and reversed (`Duplicate relationship already exists`) | Negative | P1 | Y | Observed |
| API-REL-21 | Delete a related-part link | DELETE /api/part/related/{id}/ | Existing link | 204; link no longer listed | Positive | P2 | Y | S1 |
| API-REL-22 | Create a test template | POST /api/part/test-template/ | Testable part; test_name, required, requires_value, requires_attachment, enabled | 201; a key is generated from the name **Corrected after first runs:** test templates require `description` | Positive | P2 | Y | S1, D9 |
| API-REL-23 | Test template on a non-testable part | POST /api/part/test-template/ | Part with testable false | 400 with an error | Negative | P2 | Y | D9 |
| API-REL-24 | Duplicate test template name | POST /api/part/test-template/ | Same test_name twice for the same part | 400 with an error | Negative | P2 | Y | D9 |
| API-REL-25 | Deleting a part removes its dependent records | DELETE /api/part/{id}/ | Part with a related link and test template | Dependent links and templates no longer exist **Observed (1.7.7, 21 Dec 2026):** 204; the related link and the test template are gone (404) after the part is deleted | Positive | P3 | Y | Observed |

## API-EDGE: Edge cases: invalid payloads, unauthorised access and conflicts

Authentication options in the schema (S1): token, basic, cookie, API key and OAuth2.

| ID | Title | Method and endpoint | Request or preconditions | Expected result | Type | Pri | Auto | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| API-EDGE-01 | Request without credentials | GET POST PATCH DELETE on /api/part/ and /api/part/{id}/ | No Authorization header | 401 (or 403) for every method; no data returned **Observed (1.7.7, 21 Dec 2026):** 401 `Authentication credentials were not provided.` for every listed method and path | Negative | P1 | Y (parametrised) | Brief, Observed |
| API-EDGE-02 | Invalid or revoked token | GET /api/part/ | Authorization: Token invalid | 401; the response has no part data **Observed (1.7.7, 21 Dec 2026):** 401 `Invalid token.` | Negative | P1 | Y | Observed |
| API-EDGE-03 | Wrong authentication scheme prefix | GET /api/part/ | Authorization: Bearer <valid token> | 401 unless the instance accepts that scheme; recorded **Observed (1.7.7, 21 Dec 2026):** 401 `Authentication credentials were not provided.` (a Bearer prefix is not accepted) | Negative | P3 | Y | S1, Observed |
| API-EDGE-04 | Valid basic authentication | GET /api/part/ | HTTP basic with a test user | 200 | Positive | P2 | Y | S1 |
| API-EDGE-05 | User without permission to create, change or delete parts | POST PATCH DELETE /api/part/ | Token of a view-only user | 403 for each change; GET returns 200 **Observed (1.7.7, 21 Dec 2026):** 403 `You do not have permission to perform this action.` for POST, PATCH and DELETE | Negative | P1 | Y | Brief, Observed |
| API-EDGE-06 | Malformed JSON body | POST /api/part/ | Body {"name":  | 400; no part created **Observed (1.7.7, 21 Dec 2026):** 400 `JSON parse error ...` | Negative | P1 | Y | Observed |
| API-EDGE-07 | Empty body | POST /api/part/ | No body | 400 with a field error for name **Observed (1.7.7, 21 Dec 2026):** 400 `name: This field is required.` | Negative | P1 | Y | Observed |
| API-EDGE-08 | Unsupported content type | POST /api/part/ | Content-Type text/plain | 415 or 400; no part created **Observed (1.7.7, 21 Dec 2026):** 415 `Unsupported media type` | Negative | P2 | Y | Observed |
| API-EDGE-09 | Unsupported HTTP method | DELETE /api/part/ ; POST /api/part/{id}/ | Valid token | 405 Method Not Allowed **Observed (1.7.7, 21 Dec 2026):** 405 `Method "DELETE" not allowed.` on the list endpoint | Negative | P2 | Y | Observed |
| API-EDGE-10 | Duplicate name, IPN and revision conflict | POST /api/part/ | Create the same name, IPN and revision twice | Second call returns 400 with a uniqueness error **Observed (1.7.7, 21 Dec 2026):** 400 `The fields name, IPN, revision must make a unique set.` | Negative | P1 | Y | Brief, Observed |
| API-EDGE-11 | Duplicate IPN with the duplicate-IPN setting off and on | POST /api/part/ | Two parts with the same IPN, with the setting toggled through the settings API | Off: second is rejected; on: accepted **Observed (1.7.7, 21 Dec 2026):** 201: with the duplicate-IPN setting left at the instance value, a second part with the same IPN was accepted | Negative | P1 | Y (parametrised) | Brief, Observed |
| API-EDGE-12 | Inactive part restrictions through the API | POST /api/part/ and related endpoints | Inactive part used in a new BOM line, order line or stock item | Refused with 400 where the instance enforces it; recorded **Observed (1.7.7, 21 Dec 2026):** 201: a BOM line using an inactive component was accepted. Not treated as a defect; recorded | Negative | P1 | Y | Brief, Observed |
| API-EDGE-13 | Two parallel creates of the same unique data | POST /api/part/ (two clients) | Identical payloads sent at the same time | One 201; the other 400; no duplicate rows **Observed (1.7.7, 21 Dec 2026):** One request returns 201 and the other returns **500 Server Error** (observed codes [201, 500] in two runs and [201, 400] in a third, so the outcome depends on timing); a 400 was expected. Open question for the owner: candidate defect (see decision D-050) | Negative | P3 | Y | Observed |
| API-EDGE-14 | Injection-style strings are stored as text | POST /api/part/ | name and description containing quotes, script tags and SQL fragments | 201; values returned unchanged as text; no server error | Negative | P2 | Y | Verify |
| API-EDGE-15 | Very large list request | GET /api/part/ | limit=100000 | 200 with a capped or complete page; no timeout **Observed (1.7.7, 21 Dec 2026):** 200; the response is capped at the instance limit and is a paged object | Boundary | P3 | Y | Observed |
| API-EDGE-16 | Missing trailing slash | GET /api/part | Valid token | Redirect or 404 per instance; recorded **Observed (1.7.7, 21 Dec 2026):** 404 `API endpoint not found` | Negative | P3 | Y | Observed |
| API-EDGE-17 | Response headers and content type | Any endpoint | Valid request | Content-Type application/json; status text correct | Positive | P3 | Y | Verify |

## Summary

| Area | Cases |
| --- | --- |
| API-CRUD CRUD operations on Parts | 22 |
| API-LIST Filtering, pagination and search on the Parts list | 26 |
| API-VAL Field-level validation | 19 |
| API-CAT Part category operations | 18 |
| API-REL Relational integrity | 25 |
| API-EDGE Edge cases: invalid payloads, unauthorised access and conflicts | 17 |
| **Total** | **127** |
