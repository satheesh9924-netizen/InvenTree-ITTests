# UI manual test cases: InvenTree Parts module

Generated with the agent from the Parts documentation (see `agents/`). Application under test: InvenTree stable, Parts module only.

## How to read

- **Type:** Positive, Negative or Boundary.
- **Priority:** P1 core flow or brief-named scenario; P2 important; P3 lower.
- **Basis:** the documentation page the expected result comes from (D1 to D13, key below), *Brief* when the brief names the scenario, and *Verify* when the documentation does not state the behaviour. For *Verify* cases the expected result is confirmed on the running instance and the observed behaviour is recorded as the result; they are not assumptions.

| Code | Page |
| --- | --- |
| D1 | Parts overview: docs.inventree.org/en/stable/part/ |
| D2 | Creating a Part: /part/create/ |
| D3 | Part Views: /part/views/ |
| D4 | Part Parameters: /part/parameter/ |
| D5 | Part Templates: /part/template/ |
| D6 | Part Revisions: /part/revision/ |
| D7 | Virtual Parts: /part/virtual/ |
| D8 | Trackable Parts: /part/trackable/ |
| D9 | Test Templates: /part/test/ |
| D10 | Units: /concepts/units/ |
| D11 | Data import: /concepts/data_import/ |
| D12 | Consumable Parts: /part/consumable/ |
| D13 | Parameters concept (category defaults, parametric tables): /concepts/parameters/ |

## Documentation gaps found while reading

- The Part Category page could not be retrieved, so category cases use the overview page and are marked *Verify* where needed.
- The Part Views page has no Revisions tab; the brief lists one. Revisions are covered through the revision field and the selector, and the tab question is verified on the instance.
- The documentation does not define a revision of a revision, field length limits, required fields beyond "required attributes", or the part columns of the import wizard.
- The Creating a Part page gives no field list; field limits come from the API schema in Phase 2.

## UI-CRE: Part creation (manual entry)

Source page: Creating a Part (D2) and Part Views (D3).

| ID | Title | Preconditions | Steps | Expected result | Type | Pri | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UI-CRE-01 | Create a part with only the required fields | Logged in with Part create permission | 1. Parts > Add Parts > Create Part<br>2. Enter a unique name and pick a category<br>3. Submit | Form submits; browser opens the new part detail page showing the entered values | Positive | P1 | D2 |
| UI-CRE-02 | Create a part with every optional field filled | As above; a category and a stock location exist | 1. Open Create Part<br>2. Fill name, description, IPN, revision, keywords, link, units, category, default location, minimum stock<br>3. Submit | Part saved; Part Details panel shows every value entered | Positive | P1 | D2, D3 |
| UI-CRE-03 | Submit with the required fields empty | Create Part form open | 1. Leave the required fields blank<br>2. Submit | Form is not submitted; an error is shown on each missing field; no part is created **Observed (1.7.7, 21 Dec 2026):** The form stays open with "Form Error: Errors exist for one or more form fields" and "This field is required." under Name. | Negative | P1 | D2 |
| UI-CRE-04 | Cancel the create form | Create Part form open with data typed | 1. Click Cancel (or close the dialog) | No part is created; parts list is unchanged | Negative | P3 | Verify |
| UI-CRE-05 | Create Initial Stock when the setting is enabled | Setting Create Initial Stock is on | 1. Open Create Part<br>2. Tick Create Initial Stock<br>3. Enter quantity and location<br>4. Submit<br>5. Open the Stock tab | Initial Stock section is visible; a stock item with that quantity exists on the new part | Positive | P1 | D2 |
| UI-CRE-06 | Initial Stock section hidden when the setting is disabled | Setting Create Initial Stock is off | 1. Open Create Part | No Create Initial Stock section is shown | Negative | P2 | D2 |
| UI-CRE-07 | Supplier options on a purchaseable part | Create Part form open | 1. Tick Purchaseable<br>2. Tick Add Supplier Data<br>3. Fill supplier and manufacturer part details<br>4. Submit | Supplier options appear only when Purchaseable is ticked; supplier part and manufacturer part are created | Positive | P2 | D2 |
| UI-CRE-08 | Supplier options hidden for a non-purchaseable part | Create Part form open | 1. Leave Purchaseable off | No supplier data options are shown | Negative | P2 | D2 |
| UI-CRE-09 | Add Parts menu without create permission | User has no Part create permission | 1. Open the Parts view | Add Parts menu is not available | Negative | P2 | D2 |
| UI-CRE-10 | Name length boundary | Create Part form open | 1. Enter a name at the maximum length<br>2. Submit<br>3. Repeat with one character more | Maximum length accepted; one more is rejected with a field error. The exact limit is taken from the API schema (Phase 2) | Boundary | P2 | Verify |
| UI-CRE-11 | Name with special characters and unicode | Create Part form open | 1. Enter a name such as "Resistor 10kΩ ±1% (0402)"<br>2. Submit | Part is created; the name is displayed unchanged in the list and detail view | Boundary | P3 | Verify |
| UI-CRE-12 | Create from a category view pre-fills the category | A category exists | 1. Open the category<br>2. Add Parts > Create Part | Category field is pre-filled with the current category | Positive | P3 | Verify |
| UI-CRE-13 | Category default keywords applied to a new part | Category has default keywords | 1. Create a part in that category | Keywords field shows the category default keywords | Positive | P3 | Verify |
| UI-CRE-14 | Category default parameter values applied to a new part | Parameter template linked to the category with a default value | 1. Create a part in that category<br>2. Open its Parameters tab | The parameter is present with the default value | Positive | P2 | D13 |
| UI-CRE-15 | Category default value not applied for a unique parameter template | Parameter template with uniqueness required is linked to the category with a default | 1. Create two parts in that category | The default is not applied to either part | Negative | P3 | D13 |
| UI-CRE-16 | Duplicate an existing part | A part with parameters and a BOM exists | 1. Part actions > Duplicate Part<br>2. Choose what to copy<br>3. Submit | New part created with the chosen data copied; the original is unchanged | Positive | P2 | D3, Verify |

## UI-IMP: Part import

Source page: Data import (D11) and Creating a Part (D2). The import wizard is the general InvenTree wizard; the page does not list the part columns.

| ID | Title | Preconditions | Steps | Expected result | Type | Pri | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UI-IMP-01 | Open the import wizard from the Parts view | Staff user with change permission on Part | 1. Parts > Add Parts > Import from File | Import wizard opens and asks for a data file | Positive | P1 | D2, D11 |
| UI-IMP-02 | Upload a valid CSV of parts | A CSV with valid part rows | 1. Upload the file in the wizard | Import session is created and the Map Data Fields step is shown | Positive | P1 | D11 |
| UI-IMP-03 | Column mapping is suggested and editable | Session at the mapping step | 1. Review the suggested mappings<br>2. Change one mapping<br>3. Confirm | Columns are auto-matched by name; the changed mapping is kept | Positive | P1 | D11 |
| UI-IMP-04 | Rows are validated and shown with a status | Mapping confirmed | 1. Wait for processing to finish | Each row shows Error, Pending or Imported; valid rows are Pending | Positive | P1 | D11 |
| UI-IMP-05 | Confirm rows to write them to the database | Rows Pending | 1. Select valid rows<br>2. Confirm/import | Rows become Imported; the parts appear in the parts list | Positive | P1 | D11 |
| UI-IMP-06 | Correct an error row and reprocess | A row with an invalid value | 1. Edit the row value<br>2. Reprocess | Row changes from Error to Pending | Positive | P2 | D11 |
| UI-IMP-07 | Delete a row before import | Rows Pending | 1. Delete one row<br>2. Import the rest | The deleted row is not created; the others are | Positive | P3 | D11 |
| UI-IMP-08 | Category given by ID | A category with a known ID | 1. Import a row with that category ID | Part is created in that category | Positive | P2 | D11 |
| UI-IMP-09 | Category ID that does not exist | CSV row with a non-existent category ID | 1. Upload and process | Row shows an Error for the category relation; no part is created | Negative | P1 | D11 |
| UI-IMP-10 | Category matched by name | Categories already imported or created | 1. Import a row using the category name | Category is matched by name (natural key) where supported; otherwise the user maps it manually | Positive | P3 | D11, Verify |
| UI-IMP-11 | Categories must exist before parts | CSV containing parts and categories in one file | 1. Upload and process | Multi-level import is not supported; the wizard imports one model at a time and unknown relations error | Negative | P2 | D11 |
| UI-IMP-12 | Non-staff user cannot import | User is not staff | 1. Look for the import option | Import is not available | Negative | P1 | D11 |
| UI-IMP-13 | Empty or wrong-format file | An empty file and a non-CSV file | 1. Upload each | Upload is rejected with a clear message; no session proceeds | Negative | P2 | Verify |
| UI-IMP-14 | Row that duplicates an existing part | A CSV row with the same name, IPN and revision as an existing part | 1. Upload and process | Row is flagged as an Error when the duplicate rule is violated (see UI-NEG duplicate cases) | Negative | P2 | Verify |
| UI-IMP-15 | Session status progression | New import session | 1. Follow the wizard to the end | Session passes Mapping Columns, Importing Data, Processing Data, then Complete | Positive | P3 | D11 |
| UI-IMP-16 | Update existing parts by export, edit and re-import | Admin Center access | 1. Export parts to CSV<br>2. Edit a description<br>3. Upload with ID mapped | Existing parts are updated, not duplicated | Positive | P2 | D11 |
| UI-IMP-17 | Creating and updating cannot be mixed in one session | CSV with some rows with ID and some without | 1. Upload and process | Session handles only one mode; mixed rows are rejected or flagged | Negative | P3 | D11 |
| UI-IMP-18 | Import from Supplier needs a supplier plugin | No supplier mixin plugin configured | 1. Open a category view | Import Part (supplier) option is not usable until a supplier plugin is configured | Negative | P3 | D2 |

## UI-DET: Part detail view

Source page: Part Views (D3). The brief lists a Revisions tab; the page shows a revision field and a part-revision selector, so revision tab behaviour is verified on the instance.

| ID | Title | Preconditions | Steps | Expected result | Type | Pri | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UI-DET-01 | Part Details panel content | A part with IPN, revision, keywords, link, units | 1. Open the part<br>2. Toggle Show Part Details | Panel shows IPN, name, description, revision, keywords, link, creation date and user, units (default pcs) | Positive | P1 | D3 |
| UI-DET-02 | Category breadcrumb navigation | Part in a nested category | 1. Click each breadcrumb level | Each click opens that category | Positive | P2 | D3 |
| UI-DET-03 | Edit a part | Part exists | 1. Part actions > Edit<br>2. Change description<br>3. Submit | Change is saved and shown | Positive | P1 | Brief |
| UI-DET-04 | Delete a part | Part with no dependencies, inactive if required by the instance | 1. Part actions > Delete<br>2. Confirm | Part is removed from the list | Positive | P1 | Brief, Verify |
| UI-DET-05 | Delete is refused for a locked part | PART_ENABLE_LOCKING on; part locked | 1. Try to delete the part | Deletion is refused | Negative | P2 | D1 |
| UI-DET-06 | Upload a part image | Part without image | 1. Hover over the image<br>2. Upload new image<br>3. Choose a file | Image shows on the detail page and a thumbnail appears in tables | Positive | P2 | D1 |
| UI-DET-07 | Select from existing images and delete the image | Part with image; other parts with images | 1. Hover<br>2. Select from existing images<br>3. Hover<br>4. Delete image | Image is replaced, then removed | Positive | P3 | D1 |
| UI-DET-08 | Stock tab lists stock items | Part with 2 stock items in different locations | 1. Open the Stock tab | Rows show quantity, location and status; total stock is the sum | Positive | P1 | D1, D3 |
| UI-DET-09 | Create a stock item from the Stock tab | Non-virtual part | 1. Stock tab > New Stock Item<br>2. Fill quantity and location<br>3. Submit | Item appears in the table; part total updates | Positive | P1 | D3 |
| UI-DET-10 | Stock actions need a selection | Stock tab with items | 1. Check the Stock Actions control with nothing selected, then with a row selected | Disabled with no selection; enabled after selecting | Positive | P3 | D3 |
| UI-DET-11 | Export stock from the Stock tab | Stock items exist | 1. Stock tab > Export<br>2. Choose options<br>3. Confirm | An export file is produced with the stock data | Positive | P3 | D3 |
| UI-DET-12 | Low and overstock flags | Part minimum stock 10, maximum stock 100 | 1. Make total stock 5, then 150 | Part flagged low stock at 5 and overstocked at 150 | Boundary | P2 | D1 |
| UI-DET-13 | BOM tab for an assembly | Assembly part; component parts exist | 1. Open the BOM tab<br>2. Add a line with a component and quantity | Line is listed with its required quantity | Positive | P1 | D3 |
| UI-DET-14 | Edit and delete a BOM line | BOM has a line | 1. Edit quantity<br>2. Delete the line | Quantity updates; line is removed | Positive | P2 | Brief |
| UI-DET-15 | BOM lines cannot change on a locked assembly | Locking enabled; assembly locked | 1. Try to add, edit and delete a BOM line | All three are refused | Negative | P2 | D1 |
| UI-DET-16 | Allocated tab shows allocations | Component part allocated to a pending build or sales order | 1. Open the Allocated tab | Allocation rows list the order and quantity | Positive | P2 | D3 |
| UI-DET-17 | Build Orders tab | Part with a build order | 1. Open the Build Orders tab | Build orders listed with quantity, status, creation and completion dates | Positive | P2 | D3 |
| UI-DET-18 | Parameters tab: add a parameter | A parameter template exists | 1. Parameters tab > New Parameters<br>2. Choose template<br>3. Enter data<br>4. Submit | Parameter appears with the value | Positive | P1 | D4 |
| UI-DET-19 | Parameters tab: edit and delete | Part has a parameter | 1. Edit the value<br>2. Delete the parameter | Value updates; parameter is removed | Positive | P2 | D4 |
| UI-DET-20 | Parameters on a locked part cannot change | Locking enabled; part locked | 1. Try to create, edit and delete a parameter | All are refused | Negative | P2 | D1 |
| UI-DET-21 | Variants tab: create a variant | Template part | 1. Variants tab > New Variant<br>2. Complete the Duplicate Part form<br>3. Submit | Variant is created and listed in the Variants tab | Positive | P1 | D5 |
| UI-DET-22 | Revisions listing and selector | A part with two revisions | 1. Open the part<br>2. Look for revisions in the part view and the Select Part Revision selector | Selector lists the other revisions (the open one is its current value); the Revisions area is verified on the instance because the docs show a selector, not a tab. **Observed (1.7.7, 21 Dec 2026):** no Revisions tab; the Details panel has a selector that lists the other revisions | Positive | P1 | D6, Brief, Verify |
| UI-DET-23 | Attachments tab: add files | Part exists | 1. Attachments tab<br>2. Add two files<br>3. Open one | Both are listed; each can be opened or downloaded | Positive | P1 | D3 |
| UI-DET-24 | Attachments tab: delete a file | Part with an attachment | 1. Delete the attachment | Attachment is removed | Positive | P3 | D3 |
| UI-DET-25 | Related Parts tab: link two parts | Setting for related parts enabled; two parts | 1. Related Parts tab<br>2. Add the other part | The relation is shown on both parts | Positive | P1 | D3 |
| UI-DET-26 | Related Parts hidden when disabled | Related parts setting disabled | 1. Open a part | Related Parts tab is not shown | Negative | P3 | D3 |
| UI-DET-27 | A part cannot be related to itself or twice to the same part | Related parts enabled | 1. Try to add the part to itself<br>2. Add the same relation twice | Both attempts are rejected | Negative | P2 | Verify |
| UI-DET-28 | Test Templates tab: add a template | Testable part | 1. Test Templates tab<br>2. Add template with name, description, Required<br>3. Submit | Template listed; a key is generated from the name | Positive | P1 | D9 |
| UI-DET-29 | Test Templates: name must be unique | Template named Voltage Test exists | 1. Add another template with the same name | Rejected with an error | Negative | P2 | D9 |
| UI-DET-30 | Test Templates: flags and disabling | A template exists | 1. Set Requires Value and Requires Attachment<br>2. Disable the template | Flags saved; disabled template stays for history | Positive | P2 | D9 |
| UI-DET-31 | Test Templates inherited by variants | Template part with test template and a variant | 1. Open the variant Test Templates tab | The template is shown for the variant | Positive | P2 | D9 |
| UI-DET-32 | Test Results tab only for testable parts | A testable and a non-testable part | 1. Open both | Test Results tab appears only for the testable part | Positive | P2 | D3 |
| UI-DET-33 | Tab visibility: Variants | A template and a non-template part | 1. Open both | Variants tab only for the template | Positive | P1 | D3 |
| UI-DET-34 | Tab visibility: Allocated and Used In | Component, salable and plain parts | 1. Open each | Allocated for component or salable; Used In for component only | Positive | P1 | D3 |
| UI-DET-35 | Tab visibility: BOM | Assembly and non-assembly | 1. Open both | BOM tab only for the assembly | Positive | P1 | D3 |
| UI-DET-36 | Tab visibility: Suppliers and Purchase Orders | Purchaseable and non-purchaseable | 1. Open both | Both tabs only for the purchaseable part | Positive | P1 | D3 |
| UI-DET-37 | Tab visibility: Return Orders and Sales Orders | Salable and non-salable | 1. Open both | Return Orders only for salable (feature on); Sales Orders per instance | Positive | P3 | D3, Verify |
| UI-DET-38 | Notes and Stock History tabs | Part exists | 1. Add a note<br>2. Open Stock History | Note saved; history shows stock levels over time | Positive | P3 | D3 |

## UI-CAT: Part categories: hierarchy, filtering, parametric tables

Source: Parts overview (D1), Parameters (D4, D13). The category page could not be fetched; behaviours not in the other pages are marked Verify.

| ID | Title | Preconditions | Steps | Expected result | Type | Pri | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UI-CAT-01 | Create a top-level category | Permission to add categories | 1. Parts > Categories > Add Category<br>2. Enter a name<br>3. Submit | Category appears at the top level | Positive | P1 | Brief |
| UI-CAT-02 | Create a subcategory | Parent category | 1. Open parent<br>2. Add Category<br>3. Name it<br>4. Submit | Subcategory listed under the parent; breadcrumb shows the path | Positive | P1 | D1 |
| UI-CAT-03 | Three-level hierarchy navigation | Categories A > B > C | 1. Open C<br>2. Use the breadcrumb to go to A | Navigation works at each level | Positive | P2 | D1 |
| UI-CAT-04 | Category lists parts of subcategories | Parts in A and in A > B | 1. Open A | Parts from A and from B are listed | Positive | P1 | D1 |
| UI-CAT-05 | Category lists its subcategories | A has two children | 1. Open A | Both children listed | Positive | P2 | D1 |
| UI-CAT-06 | Part entry in the list shows key data | Part with image and stock | 1. Open the category | Row shows name, description, thumbnail, category and stock level | Positive | P2 | D1 |
| UI-CAT-07 | Filter the category parts list | Parts with different attributes | 1. Apply one filter, then two filters, then clear | The list narrows with each filter; clearing restores it | Positive | P1 | D1 |
| UI-CAT-08 | Search within a category | Several parts | 1. Type part of a name in the search box | Only matching parts remain | Positive | P2 | Brief |
| UI-CAT-09 | Switch subcategory inclusion | Parts in subcategories | 1. Turn inclusion of subcategories off and on | Parts of subcategories disappear and reappear | Positive | P3 | Verify |
| UI-CAT-10 | Edit a category and move it under another parent | Two categories | 1. Edit B<br>2. Change parent to another category<br>3. Submit | Category moves; breadcrumb and counts update | Positive | P2 | Verify |
| UI-CAT-11 | Category cannot become its own parent or a descendant | A > B | 1. Edit A<br>2. Set parent to B | Rejected with an error **Observed (1.7.7, 21 Dec 2026):** The Edit form shows an error "Invalid choice" on Parent Category and stays open; the category keeps its old parent. | Negative | P1 | Brief, Verify |
| UI-CAT-12 | Set a default location and default keywords | A stock location exists | 1. Edit category<br>2. Set default location and keywords<br>3. Submit | Values saved and shown | Positive | P3 | Verify |
| UI-CAT-13 | Structural category cannot hold parts | Category marked structural | 1. Create a part directly in it | Creation is refused | Negative | P2 | Verify |
| UI-CAT-14 | Delete a category that has parts or subcategories | Category with a part and a child | 1. Delete<br>2. Choose what happens to parts and children | Behaviour matches the chosen option; nothing is lost silently | Negative | P2 | Verify |
| UI-CAT-15 | Duplicate category name under the same parent | Category X under A | 1. Create another X under A | Rejected, or accepted per instance rule | Negative | P3 | Verify |
| UI-CAT-16 | Parametric table in a category | Parts with parameters in the category | 1. Open the category<br>2. Open the Parameters tab | One table shows the parameters of all parts in the category **Observed (1.7.7, 21 Dec 2026):** In 1.7.7 the category's Parameters tab lists the category's default parameter templates (empty here). The one table of parameter values for all parts is the Parametric View switch on the Parts tab: one column per parameter template (heading shows the unit), one row per part. | Positive | P1 | D4 |
| UI-CAT-17 | Sort the parametric table with unit conversion | Same parameter in mm and in inch on two parts | 1. Click the parameter column header | Parts are sorted by value after unit conversion | Positive | P1 | D4 |
| UI-CAT-18 | Filter the parametric table | Capacitors with Package Type 0402 and others | 1. Filter Package Type = 0402 | Only 0402 parts are listed | Positive | P1 | D4, D13 |
| UI-CAT-19 | Parametric view on the top-level parts table | Parts with parameters | 1. Parts view<br>2. Click Parametric View | Parts table switches to parametric view with sorting and filtering | Positive | P2 | D13 |
| UI-CAT-20 | Parametric table for a category without parameters | Category with parts without parameters | 1. Open the Parameters tab | Empty state shown; no errors | Boundary | P3 | Verify |

## UI-ATT: Part attributes

Source: Parts overview (D1) and attribute pages (D5, D7, D8, D9, D12). Attributes: Virtual, Template, Assembly, Component, Trackable, Purchaseable, Salable, Active/Inactive, plus Testable, Consumable and Locked.

| ID | Title | Preconditions | Steps | Expected result | Type | Pri | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UI-ATT-01 | Virtual: no stock allowed | Virtual part | 1. Open the part<br>2. Try to create a stock item | Stock UI is hidden; creating stock is refused | Negative | P1 | D7 |
| UI-ATT-02 | Virtual: usable in a BOM, not allocated in builds | Assembly with a virtual component | 1. Add the virtual part to the BOM<br>2. Create a build order | Virtual line listed in the BOM, hidden from required parts in the build, included in cost | Positive | P2 | D7 |
| UI-ATT-03 | Virtual: on a sales order without allocation | Salable virtual part | 1. Add it to a sales order | Line added; no stock allocation needed | Positive | P3 | D7 |
| UI-ATT-04 | Template: enable and see the Variants tab | Plain part | 1. Details tab<br>2. Toggle Template on | Variants tab appears | Positive | P1 | D5 |
| UI-ATT-05 | Template: turn off when variants exist | Template with a variant | 1. Turn Template off | Refused or variants handled per instance rule | Negative | P2 | Verify |
| UI-ATT-06 | Template stock includes variants | Template and variant with stock 5 and 7 | 1. View the template stock | Template stock includes the variants (12) | Positive | P2 | D5 |
| UI-ATT-07 | Assembly: BOM tab appears | Plain part | 1. Toggle Assembly on | BOM tab appears | Positive | P1 | D3 |
| UI-ATT-08 | Assembly: turn off with BOM lines present | Assembly with lines | 1. Toggle Assembly off | Refused or per instance rule | Negative | P3 | Verify |
| UI-ATT-09 | Component: usable in a BOM and Used In tab | Component part and assembly | 1. Add the component to the BOM<br>2. Open Used In on the component | Assembly listed under Used In | Positive | P1 | D1, D3 |
| UI-ATT-10 | Non-component cannot be added to a BOM | Part with Component off | 1. Try adding it to a BOM | Not offered or refused | Negative | P2 | Verify |
| UI-ATT-11 | Trackable: serial number single value | Trackable part | 1. New Stock Item<br>2. Serial 1<br>3. Submit | One stock item with serial 1 | Positive | P1 | D8 |
| UI-ATT-12 | Trackable: list and range of serials | Trackable part | 1. Create stock with 1,3,5 and then 10-12 | Items created for 1, 3, 5 and 10, 11, 12 | Positive | P1 | D8 |
| UI-ATT-13 | Trackable: next serial and start-plus forms | Highest serial is 3 | 1. Use ~, 4+ with quantity 3, and 2+2 | Serials follow the documented patterns (next number, 4-5-6, 2-3-4) | Boundary | P2 | D8 |
| UI-ATT-14 | Trackable: duplicate serial refused | Serial 5 exists | 1. Create another item with serial 5 | Rejected with an error | Negative | P1 | D8 |
| UI-ATT-15 | Trackable: serial unique across template and variants | Template and variant, serial 7 on the template | 1. Create serial 7 on the variant | Rejected | Negative | P2 | D5 |
| UI-ATT-16 | Trackable: invalid serial text | Trackable part | 1. Enter "abc--" as serial | Rejected with an error | Negative | P3 | D8, Verify |
| UI-ATT-17 | Purchaseable: Suppliers and Purchase Orders tabs | Plain part | 1. Toggle Purchaseable on | Suppliers and Purchase Orders tabs appear; supplier part can be added | Positive | P1 | D1, D3 |
| UI-ATT-18 | Salable: appears on sales orders | Salable part | 1. Create a sales order<br>2. Add the part | Part can be added; non-salable part cannot | Positive | P1 | D1 |
| UI-ATT-19 | Active by default | Create a part without changing attributes | 1. Open the part | Part is Active | Positive | P1 | D1 |
| UI-ATT-20 | Make a part inactive and find it again | Active part | 1. Edit<br>2. Untick Active<br>3. Submit<br>4. Filter the list by inactive | Part is flagged inactive and remains in the database and in the filtered list | Positive | P1 | D1 |
| UI-ATT-21 | Inactive part restrictions | Inactive part | 1. Try to add it to a BOM, an order and to create stock | Actions are unavailable or refused (exact set verified on the instance) | Negative | P1 | D1, Brief, Verify |
| UI-ATT-22 | Reactivate an inactive part | Inactive part | 1. Tick Active<br>2. Submit | Part is available again for actions | Positive | P2 | D1 |
| UI-ATT-23 | Testable: enables test templates | Plain part | 1. Toggle Testable on | Test Templates and Test Results tabs appear | Positive | P2 | D9 |
| UI-ATT-24 | Consumable: stock not consumed by a build | Consumable component in a BOM | 1. Complete a build | Component is not allocated and its stock is unchanged | Positive | P3 | D12 |
| UI-ATT-25 | Lock a part | PART_ENABLE_LOCKING on | 1. Lock the part<br>2. Try delete, BOM edit, parameter edit | All refused; with the setting off, lock state is ignored | Negative | P2 | D1 |
| UI-ATT-26 | Attribute combinations | Create parts with Assembly+Component, Virtual+Trackable, Template+Assembly | 1. Save each combination | Allowed or refused with a clear message; no server error | Boundary | P3 | Verify |

## UI-UOM: Units of measure

Source: Parts overview (D1) and Units (D10).

| ID | Title | Preconditions | Steps | Expected result | Type | Pri | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UI-UOM-01 | Default unit is blank (pieces) | New part without units | 1. Open the part details | Units show pcs; stock counted in pieces | Positive | P1 | D1 |
| UI-UOM-02 | Set a physical unit | Part | 1. Edit<br>2. Units = m<br>3. Submit | Unit saved; stock quantities show metres | Positive | P1 | D1, D10 |
| UI-UOM-03 | Unit is case sensitive | Part | 1. Set units to kg, then to KG | kg accepted; KG rejected with a field error | Negative | P1 | D10 |
| UI-UOM-04 | Unknown unit rejected | Part | 1. Set units to "foo" | Rejected with a field error | Negative | P2 | D10 |
| UI-UOM-05 | Custom unit definition | Admin user | 1. Settings > Physical Units > add a custom unit<br>2. Use it on a part | Custom unit is accepted on the part | Positive | P2 | D10 |
| UI-UOM-06 | Dimensionless custom unit uses definition 1 | Admin user | 1. Add custom unit with definition 1 | Created; usable as a dimensionless unit | Boundary | P3 | D10 |
| UI-UOM-07 | Built-in dimensionless units | Part | 1. Set units to dozen, then each | Both accepted | Positive | P3 | D10 |
| UI-UOM-08 | Supplier pack size in a compatible unit | Part with base unit m, purchaseable | 1. Add supplier part with pack quantity 100 ft | Accepted; converted to 30.48 m | Positive | P1 | D1 |
| UI-UOM-09 | Supplier pack size 50 cm and 12 inches | As above | 1. Add pack quantities 50 cm and 12 inches | Both accepted and converted to metres | Positive | P2 | D1 |
| UI-UOM-10 | Supplier pack size without a unit | As above | 1. Add pack quantity 10 | Treated as 10 in the base unit | Boundary | P2 | D1 |
| UI-UOM-11 | Supplier pack size in an incompatible unit | As above | 1. Add pack quantity 5 kg | Rejected with an error | Negative | P1 | D1, D10 |
| UI-UOM-12 | Parameter value in a compatible unit is converted | Template with unit mm | 1. Add a parameter value 2 in | Accepted and converted | Positive | P2 | D4 |
| UI-UOM-13 | Parameter value in an incompatible unit | Template with unit mm; Enforce part parameters on | 1. Add a value 5 kg | Rejected; with the setting off, accepted | Negative | P1 | D4 |
| UI-UOM-14 | Scientific and engineering notation | Template with a unit | 1. Enter 1E-3, 10k3, then 1e3 | 1E-3 and 10k3 valid; lowercase 1e3 invalid | Boundary | P2 | D10 |
| UI-UOM-15 | Feet and inches shorthand | Length template | 1. Enter 3' and 6", then 3'6" | 3' and 6" valid; 3'6" not supported | Boundary | P3 | D10 |
| UI-UOM-16 | Change the unit of a part that has stock | Part with stock and unit pcs | 1. Change unit to m | Allowed or refused per instance; no data corruption | Negative | P3 | Verify |

## UI-REV: Part revisions

Source: Part Revisions (D6) and Part Templates (D5). The page does not say how a revision of a revision behaves; that case is verified on the instance.

| ID | Title | Preconditions | Steps | Expected result | Type | Pri | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UI-REV-01 | Create a revision with Duplicate Part | Part ABC exists | 1. Part actions > Duplicate Part<br>2. Revision Of = ABC<br>3. Revision = B<br>4. Submit | Redirected to the new revision; it links back to ABC | Positive | P1 | D6 |
| UI-REV-02 | Revision is a full part | Revision B created | 1. Open B: stock, parameters, BOM and part number | B has its own part number, stock items, parameters and BOM | Positive | P2 | D6 |
| UI-REV-03 | Original data is unaffected | ABC has stock, build and purchase orders | 1. Create revision B | Stock, build orders and purchase orders still point to ABC | Positive | P1 | D6 |
| UI-REV-04 | Select Part Revision dropdown appears only with several revisions | Part with one revision and part with two | 1. Open both | Dropdown is shown only on the part with several revisions | Positive | P1 | D6 |
| UI-REV-05 | Switch revision with the dropdown | Two revisions | 1. Select the other revision | Page opens the selected revision | Positive | P2 | D6 |
| UI-REV-06 | A part cannot be a revision of itself | Part ABC | 1. Duplicate<br>2. Revision Of = ABC<br>3. Submit while editing ABC itself | Rejected: circular reference error | Negative | P1 | D6 |
| UI-REV-07 | Circular revision chain | B is a revision of A | 1. Edit A<br>2. Set Revision Of = B | Rejected; no loop is created | Negative | P1 | Brief, Verify |
| UI-REV-08 | Revision code must be unique per original part | ABC has revision B | 1. Create another revision of ABC with code B | Rejected with an error | Negative | P1 | D6 |
| UI-REV-09 | Same revision code on a different part is allowed | ABC rev B and XYZ | 1. Create revision B of XYZ | Accepted | Positive | P2 | D6 |
| UI-REV-10 | Template part cannot have revisions | Template part | 1. Create a revision of the template | Rejected | Negative | P1 | D6 |
| UI-REV-11 | Variant part can have revisions | Variant of a template | 1. Create a revision of the variant | Accepted | Positive | P2 | D6 |
| UI-REV-12 | Revision of a variant must share the same template | Variants V1 (template T1) and V2 (template T2) | 1. Create a revision of V1 pointing at V2 | Rejected | Negative | P1 | D6 |
| UI-REV-13 | Revision of a revision | B is a revision of A | 1. Create C with Revision Of = B | Prevented or handled per instance rule; result recorded and the case marked pass or fail | Negative | P1 | Brief, Verify |
| UI-REV-14 | Revision field hidden when Part Revisions is disabled | Global setting Part Revisions off | 1. Open the Create Part form | Revision field is not shown | Negative | P2 | D6 |
| UI-REV-15 | Assembly Revision Only restricts revisions | Setting on; non-assembly part | 1. Create a revision of the non-assembly part | Rejected; an assembly part is accepted | Negative | P2 | D6 |
| UI-REV-16 | Blank revision with Revision Of set | Part ABC | 1. Duplicate with Revision Of = ABC and Revision empty | Rejected or accepted per instance; result recorded | Boundary | P3 | Verify |

## UI-NEG: Negative and boundary scenarios

Source: the brief (negative and boundary scenarios) and the pages named in each row.

| ID | Title | Preconditions | Steps | Expected result | Type | Pri | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UI-NEG-01 | Duplicate IPN, setting that allows duplicates | Setting allowing duplicate IPN is on; part with IPN R-100 | 1. Create another part with IPN R-100 and a different name | Created or refused per setting; result matches the setting description | Negative | P1 | Brief, Verify |
| UI-NEG-02 | Duplicate IPN, setting that forbids duplicates | Duplicate IPN setting is off | 1. Create another part with IPN R-100 | Rejected with an IPN error; no part created | Negative | P1 | Brief, Verify |
| UI-NEG-03 | Same name, same IPN and same revision | Part exists | 1. Create a part with identical name, IPN and revision | Rejected with a uniqueness error **Observed (1.7.7, 21 Dec 2026):** The form stays open with "The fields name, IPN, revision must make a unique set." | Negative | P1 | Verify |
| UI-NEG-04 | IPN maximum length | Create Part form | 1. Enter IPN at the maximum, then one more | Limit enforced with a field error (limit from the API schema) | Boundary | P2 | Verify |
| UI-NEG-05 | Negative and inverted stock levels | Create Part form | 1. Minimum stock -1, then minimum 50 with maximum 10 | Negative rejected; inverted pair handled per instance | Boundary | P3 | Verify |
| UI-NEG-06 | Invalid link URL | Create Part form | 1. Enter "not a url" in the link field | Field error shown | Negative | P2 | Verify |
| UI-NEG-07 | Inactive part cannot be used in a new order | Inactive purchaseable part | 1. Create a purchase order<br>2. Add the part | Part is not selectable or is refused | Negative | P1 | Brief, D1 |
| UI-NEG-08 | Delete a part used in a BOM | Part used as a component | 1. Delete it | Refused or removes the BOM lines after a clear warning | Negative | P2 | Verify |
| UI-NEG-09 | Delete a part with stock | Part with stock | 1. Delete it | Refused or warned; stock not orphaned silently | Negative | P2 | Verify |
| UI-NEG-10 | Read-only user cannot change parts | User with view-only permission | 1. Open a part and a category | No create, edit or delete actions are offered | Negative | P1 | D2 |
| UI-NEG-11 | Revision of a revision is prevented | Revision B of A | 1. Try to create C as a revision of B | Behaviour recorded; expected to be prevented per the brief | Negative | P1 | Brief, Verify |
| UI-NEG-12 | Variant of a variant | Variant V of template T | 1. Create a variant whose template is V | Allowed or refused per instance rule; result recorded | Negative | P2 | Verify |
| UI-NEG-13 | Very long description and notes | Create Part form | 1. Enter a very long description and a large note | Length limit shown as a field error; notes saved | Boundary | P3 | Verify |
| UI-NEG-14 | Session expiry during a form | Logged-in user | 1. Expire the session<br>2. Submit a form | User is sent to the login page; no partial data saved | Negative | P3 | Verify |

## Summary

| Area | Cases |
| --- | --- |
| UI-CRE Part creation (manual entry) | 16 |
| UI-IMP Part import | 18 |
| UI-DET Part detail view | 38 |
| UI-CAT Part categories: hierarchy, filtering, parametric tables | 20 |
| UI-ATT Part attributes | 26 |
| UI-UOM Units of measure | 16 |
| UI-REV Part revisions | 16 |
| UI-NEG Negative and boundary scenarios | 14 |
| **Total** | **164** |
