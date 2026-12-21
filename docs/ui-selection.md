# UI test selection

Status: proposal (Task 4), for review before any test is built. Source: `test-cases/ui-manual-tests.md` (164 cases). Owner decision D-055: cap at 45 tests.

## 1. How the 45 were chosen

The plan asked for 30 to 45 tests that include every P1 case and every case marked *Brief*. There are 68 P1 cases, so both cannot hold. The owner chose to cap at 45 (D-055). Order of choice:

1. Every case whose basis is *Brief* (the scenarios the assessment brief names). All are in; NEG-11 shares one test with REV-13.
2. Core P1 cases that work with data the test creates through the API and need no settings change, import or extra setup.
3. Two stable P2 cases that are cheap and close to the above: DET-02 and DET-05. (DET-14, a P2 case, is already in through the Brief rule.)

The cut is made on cost and dependency, not on risk. The reasons in section 4 are my judgement and can be changed.

Result: **45 cases** (46 with NEG-11, which shares a test with REV-13), delivered as **41 test methods** (three cross-functional flows absorb seven cases). P1 covered: 42 of 68. Excluded P1: 26, each with a reason below.

## 2. Selected cases

| Case | Title | Pri | Type | Basis | Test class | Notes |
|---|---|---|---|---|---|---|
| UI-CAT-01 | Create a top-level category | P1 | Positive | Brief | CategoryTests |  |
| UI-CAT-02 | Create a subcategory | P1 | Positive | D1 | CategoryTests |  |
| UI-CAT-04 | Category lists parts of subcategories | P1 | Positive | D1 | CategoryTests |  |
| UI-CAT-07 | Filter the category parts list | P1 | Positive | D1 | CategoryTests | Demo-readable candidate. |
| UI-CAT-08 | Search within a category | P2 | Positive | Brief | CategoryTests | Demo-readable candidate. |
| UI-CAT-11 | Category cannot become its own parent or a descendant | P1 | Negative | Brief, Verify | CategoryTests | Basis includes Verify: expected result is confirmed on the instance and recorded. |
| UI-CAT-16 | Parametric table in a category | P1 | Positive | D4 | CategoryTests | Needs parameters on parts in the category; data created through the API. |
| UI-DET-08 | Stock tab lists stock items | P1 | Positive | D1, D3 | FlowTests (flow A) |  |
| UI-DET-09 | Create a stock item from the Stock tab | P1 | Positive | D3 | FlowTests (flow A) |  |
| UI-DET-13 | BOM tab for an assembly | P1 | Positive | D3 | FlowTests (flow B) |  |
| UI-DET-14 | Edit and delete a BOM line | P2 | Positive | Brief | FlowTests (flow B) |  |
| UI-ATT-20 | Make a part inactive and find it again | P1 | Positive | D1 | FlowTests (flow C) |  |
| UI-ATT-21 | Inactive part restrictions | P1 | Negative | D1, Brief, Verify | FlowTests (flow C) | Verify: restrictions on an inactive part are confirmed on the instance first. |
| UI-NEG-07 | Inactive part cannot be used in a new order | P1 | Negative | Brief, D1 | FlowTests (flow C) | Cross-module: Parts to Purchasing. Needs a supplier part, created through the API. |
| UI-CRE-01 | Create a part with only the required fields | P1 | Positive | D2 | PartCreateTests |  |
| UI-CRE-02 | Create a part with every optional field filled | P1 | Positive | D2, D3 | PartCreateTests |  |
| UI-CRE-03 | Submit with the required fields empty | P1 | Negative | D2 | PartCreateTests |  |
| UI-NEG-01 | Duplicate IPN, setting that allows duplicates | P1 | Negative | Brief, Verify | PartCreateTests | Needs the duplicate-IPN setting changed through the API and restored afterwards; setting key to be confirmed on the instance. Basis includes Verify: expected result is confirmed on the instance and recorded. |
| UI-NEG-02 | Duplicate IPN, setting that forbids duplicates | P1 | Negative | Brief, Verify | PartCreateTests | Same setting, opposite value. Basis includes Verify: expected result is confirmed on the instance and recorded. |
| UI-NEG-03 | Same name, same IPN and same revision | P1 | Negative | Verify | PartCreateTests | Basis includes Verify: expected result is confirmed on the instance and recorded. |
| UI-ATT-01 | Virtual: no stock allowed | P1 | Negative | D7 | PartDetailTests |  |
| UI-ATT-04 | Template: enable and see the Variants tab | P1 | Positive | D5 | PartDetailTests |  |
| UI-ATT-19 | Active by default | P1 | Positive | D1 | PartDetailTests |  |
| UI-DET-01 | Part Details panel content | P1 | Positive | D3 | PartDetailTests | Demo-readable candidate. |
| UI-DET-02 | Category breadcrumb navigation | P2 | Positive | D3 | PartDetailTests | Demo-readable candidate. |
| UI-DET-03 | Edit a part | P1 | Positive | Brief | PartDetailTests |  |
| UI-DET-04 | Delete a part | P1 | Positive | Brief, Verify | PartDetailTests | Delete needs the part made inactive first (observed: Delete is disabled while active). Basis includes Verify: expected result is confirmed on the instance and recorded. |
| UI-DET-05 | Delete is refused for a locked part | P2 | Negative | D1 | PartDetailTests |  |
| UI-DET-18 | Parameters tab: add a parameter | P1 | Positive | D4 | PartDetailTests |  |
| UI-DET-21 | Variants tab: create a variant | P1 | Positive | D5 | PartDetailTests |  |
| UI-DET-22 | Revisions listing and selector | P1 | Positive | D6, Brief, Verify | PartDetailTests | Basis includes Verify: expected result is confirmed on the instance and recorded. |
| UI-DET-23 | Attachments tab: add files | P1 | Positive | D3 | PartDetailTests | Uploads a small generated file. |
| UI-DET-25 | Related Parts tab: link two parts | P1 | Positive | D3 | PartDetailTests |  |
| UI-DET-28 | Test Templates tab: add a template | P1 | Positive | D9 | PartDetailTests |  |
| UI-DET-33 | Tab visibility: Variants | P1 | Positive | D3 | PartDetailTests |  |
| UI-DET-35 | Tab visibility: BOM | P1 | Positive | D3 | PartDetailTests |  |
| UI-UOM-02 | Set a physical unit | P1 | Positive | D1, D10 | PartDetailTests |  |
| UI-UOM-03 | Unit is case sensitive | P1 | Negative | D10 | PartDetailTests |  |
| UI-NEG-10 | Read-only user cannot change parts | P1 | Negative | D2 | PartPermissionTests | Signs in as the view-only user `qa_viewer`; not run on the demo. |
| UI-REV-01 | Create a revision with Duplicate Part | P1 | Positive | D6 | RevisionTests |  |
| UI-REV-03 | Original data is unaffected | P1 | Positive | D6 | RevisionTests |  |
| UI-REV-06 | A part cannot be a revision of itself | P1 | Negative | D6 | RevisionTests |  |
| UI-REV-07 | Circular revision chain | P1 | Negative | Brief, Verify | RevisionTests | Basis includes Verify: expected result is confirmed on the instance and recorded. | **Not automated (D-059):** the instance accepts the case's invalid input; recorded as a finding in docs/findings.md.
| UI-REV-08 | Revision code must be unique per original part | P1 | Negative | D6 | RevisionTests |  |
| UI-REV-13 | Revision of a revision | P1 | Negative | Brief, Verify | RevisionTests | Also covers NEG-11 (same scenario). Basis includes Verify: expected result is confirmed on the instance and recorded. | **Not automated (D-059):** the instance accepts the case's invalid input; recorded as a finding in docs/findings.md.

## 3. Cross-functional flows (three)

| Flow | Spans | Steps | Absorbs |
|---|---|---|---|
| A: part to stock | Parts and Stock | Create a category and a part in it (UI), add a stock item from the part's Stock tab, check the stock count on the part page and in the parts list | UI-DET-08, UI-DET-09 |
| B: assembly and BOM | Parts and BOM | Create a component and an assembly, add the component as a BOM line from the assembly's BOM tab, check the line, edit its quantity, delete it | UI-DET-13, UI-DET-14 |
| C: part lifecycle and purchasing | Parts and Purchasing | Make a purchaseable part inactive, find it again with the inactive filter, check its restrictions, then check that it cannot be used in a new purchase order | UI-ATT-20, UI-ATT-21, UI-NEG-07 |

Flows B and C use data created through the API for anything not under test (supplier, purchase order shell).

## 4. Excluded P1 cases (26) and why

| Case | Title | Reason |
|---|---|---|
| UI-CRE-05 | Create Initial Stock when the setting is enabled | Needs the Initial Stock global setting switched on; settings toggles are kept out of the first set. |
| UI-IMP-01 | Open the import wizard from the Parts view | Import wizard (multi-step file upload); separate area, needs fixture CSVs. Candidate for a later batch. |
| UI-IMP-02 | Upload a valid CSV of parts | Import wizard, as IMP-01. |
| UI-IMP-03 | Column mapping is suggested and editable | Import wizard, as IMP-01. |
| UI-IMP-04 | Rows are validated and shown with a status | Import wizard, as IMP-01. |
| UI-IMP-05 | Confirm rows to write them to the database | Import wizard, as IMP-01. |
| UI-IMP-09 | Category ID that does not exist | Import wizard, as IMP-01. |
| UI-IMP-12 | Non-staff user cannot import | Import wizard plus a non-staff user, as IMP-01. |
| UI-DET-34 | Tab visibility: Allocated and Used In | Same mechanism as DET-33 and DET-35 (a tab appears when an attribute is on); two of the family are automated. |
| UI-DET-36 | Tab visibility: Suppliers and Purchase Orders | Same family as DET-33 and DET-35. |
| UI-CAT-17 | Sort the parametric table with unit conversion | Parametric table sorting with unit conversion; complex table, kept manual. |
| UI-CAT-18 | Filter the parametric table | Parametric table filtering, as CAT-17. |
| UI-ATT-07 | Assembly: BOM tab appears | Same family as DET-35 (Assembly turns the BOM tab on). |
| UI-ATT-09 | Component: usable in a BOM and Used In tab | Needs a BOM line to see Used In; the BOM path is covered by flow B. |
| UI-ATT-11 | Trackable: serial number single value | Serial number entry through the stock form; not mapped yet. |
| UI-ATT-12 | Trackable: list and range of serials | As ATT-11. |
| UI-ATT-14 | Trackable: duplicate serial refused | As ATT-11. |
| UI-ATT-17 | Purchaseable: Suppliers and Purchase Orders tabs | Same family as DET-33 and DET-35; Purchase Orders path is touched by flow C. |
| UI-ATT-18 | Salable: appears on sales orders | Needs a sales order; outside the Parts module screens. |
| UI-UOM-01 | Default unit is blank (pieces) | Default blank unit is already checked inside CRE-01 (the unit field is left blank). |
| UI-UOM-08 | Supplier pack size in a compatible unit | Needs a supplier part form; not mapped yet. |
| UI-UOM-11 | Supplier pack size in an incompatible unit | As UOM-08. |
| UI-UOM-13 | Parameter value in an incompatible unit | Parameter unit checks; parametric forms not mapped yet. |
| UI-REV-04 | Select Part Revision dropdown appears only with several revisions | Depends on the Part Revisions setting and several revisions; settings toggles kept out of the first set. |
| UI-REV-10 | Template part cannot have revisions | Template part rule; candidate for the next batch. |
| UI-REV-12 | Revision of a variant must share the same template | Needs a template with variants; candidate for the next batch. |

The other 92 cases (P2 and P3 not listed above) stay manual-only. They remain in the manual case file and in the coverage map.

## 5. Items for the owner

1. **Verify cases.** 9 selected cases have *Verify* in their basis (listed in section 2). The plan says to ask before automating these. Recommended: automate them, with the expected result confirmed on the instance first and recorded in `agents/fixes-log.md`; tell me if any should stay manual.
2. **Settings changes.** UI-NEG-01 and UI-NEG-02 need a global setting changed through the API and restored. This changes the local instance for the duration of the test only. OK?
3. **Demo subset.** Candidates for read-only runs on the public demo: UI-CAT-07, UI-CAT-08, UI-DET-01, UI-DET-02. They would use the demo's existing parts through the `reader` login, so they differ from the local tests that create their own data. To be confirmed in Task 5.
4. **Mapping gaps.** Stock-item form, BOM line form, parameter form, test-template form, related-parts and attachment dialogs are not mapped yet. I will map each form when its first test is built (batch order below) and record the labels in `docs/ui-discovery.md`.

## 6. Build batches

| Batch | Content | Cases |
|---|---|---|
| 1 | Foundation (pom, settings, session, auth state, API client, cleanup) plus sign-in check and list/search | CAT-07, CAT-08, DET-01, DET-02 |
| 2 | Create and validation | CRE-01, CRE-02, CRE-03, NEG-03, NEG-01, NEG-02 |
| 3 | Categories | CAT-01, CAT-02, CAT-04, CAT-11, CAT-16 |
| 4 | Part detail tabs and attributes | DET-03, DET-04, DET-05, DET-18, DET-21, DET-22, DET-23, DET-25, DET-28, DET-33, DET-35, ATT-01, ATT-04, ATT-19, UOM-02, UOM-03 |
| 5 | Revisions and permissions | REV-01, REV-03, REV-06, REV-07, REV-08, REV-13, NEG-10 |
| 6 | Cross-functional flows | Flow A, B, C |

Each batch is built, run and reported on before the next one starts.
