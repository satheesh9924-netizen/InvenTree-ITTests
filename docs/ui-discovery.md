# UI discovery: InvenTree 1.7.7 (apiVersion 570), Parts module

Observed on 21 Dec 2026 against the local Docker instance, signed in as `qa_admin`, desktop viewport 1400x900, built-in browser. Nothing here is assumed; each item was read from the live page. Only Parts pages were explored. Parametric view, import wizard, BOM, variants and the view-only user's screens are still unmapped and will be checked when a test needs them.

## 1. Base paths and login

| Item | Value |
|---|---|
| UI base | `http://localhost/web/` |
| Login | `/web/login`; username box `aria-label=login-username`, password box `login-password`, button "Log In"; a hidden TOTP input is also present |
| After login | lands on the dashboard; toast "Logged In / Successfully logged in" |
| Parts list | `/web/part/category/index/parts` (Parts tab) and `/web/part/category/index/subcategories` (Part Categories tab) |
| Part detail | `/web/part/<id>/` with tab paths `stock`, `allocations`, `used_in`, `pricing`, `suppliers`, `purchase_orders`, `related_parts`, `parameters`, `attachments`, `notes` (verified: stock, related_parts, parameters, attachments, notes, pricing) |
| Footer | shows `1.7.7 | 570` |

## 2. Test ids and labels (what the tests can rely on)

- `data-testid` exists on one element only: `breadcrumb-list`. Everything else has none.
- Almost every control instead carries a stable `aria-label` that works as a hook with Playwright `getByLabel`, `getByRole(name=...)` or `[aria-label="..."]`. The labels are English identifiers (not translated text), so they are more stable than visible text.
- Decision D-054: stock InvenTree, no patching. Page objects use these labels first, then role and visible text. `getByTestId` is used for `breadcrumb-list` only.

| Area | Locators found |
|---|---|
| Top bar | `navigation-menu`, `open-search`, `open-spotlight`, `barcode-scan-button-any`, `open-notifications`, `open-alerts` |
| Main tabs | role=tab names Dashboard, Parts, Stock, Manufacturing, Purchasing, Sales |
| Breadcrumb | `nav-breadcrumb-action`, `breadcrumb-0-parts`, testid `breadcrumb-list` |
| Parts panel | `panel-group-partcategory`, `panel-tabs-partcategory`, `nav-panel-partcategory-subcategories`, `nav-panel-partcategory-parts` |
| View switch | `segmented-icon-control-table`, `segmented-icon-control-parametric` |
| Table toolbar | `table-search-input`, `table-refresh`, `table-select-columns`, `table-select-filters`, `table-export-data`; select-all checkbox `Select all records` |
| List actions | `action-menu-printing-actions`, `action-menu-part-actions` (both disabled until rows are selected), `action-menu-add-parts` with items `action-menu-add-parts-create-part` and `action-menu-add-parts-import-from-file` |
| Category page | `action-menu-category-actions`, `action-button-add-part-category`, `action-menu-stock-actions` |
| Filters | drawer: `filter-drawer-close`, buttons "Add Filter", "Clear Filters", "Save Filters" |
| Part detail | `panel-group-part`, `panel-tabs-part`, `nav-panel-part-<name>`; header actions `action-button-open-in-admin-interface`, `action-button-subscribe-to-notifications`, `action-menu-barcode-actions`, `action-menu-printing-actions`, `action-menu-stock-actions`, `action-menu-part-actions` |
| Part actions menu | `action-menu-part-actions-duplicate`, `-edit`, `-delete` |

## 3. Add / Edit Part form (dialog titled "Add Part" / "Edit Part")

Field hooks are `aria-label=<kind>-field-<apiName>`: `tree-field-category`, `text-field-name` (required), `text-field-IPN`, `text-field-description`, `text-field-revision`, `related-field-revision_of`, `related-field-variant_of`, `text-field-keywords`, `tags-field-tags`, `text-field-units`, `text-field-link`, `tree-field-default_location`, `number-field-minimum_stock`, `number-field-maximum_stock`, `related-field-responsible`, and checkboxes `boolean-field-<component|assembly|is_template|testable|trackable|purchaseable|salable|virtual|consumable|locked|active|copy_category_parameters>`. A "Supplier Information" accordion adds `related-field-initial_supplier.supplier`, `text-field-initial_supplier.sku`, `related-field-initial_supplier.manufacturer`, `text-field-initial_supplier.mpn`. The footer has a "Keep form open" switch and the buttons Cancel and Submit. Edit reuses the same labels, pre-filled.

## 4. Behaviours observed

- Submitting a valid Add Part form (name + description) navigates straight to `/web/part/<id>/` and shows a toast "Success / New Created".
- Clicking a row of the parts table opens that part's detail page (the URL gains navigation query parameters such as `?_na=...`, so URL assertions must use a pattern, not equality).
- A fresh list shows "No records found" when nothing matches. Typing in `table-search-input` filters the table.
- The `Delete` menu item is disabled for an active part (consistent with the API rule "Cannot delete this part as it is still active").
- Part detail: new parts show "NO STOCK"; the Details panel lists Name, Description, Category and flag rows (Active, Locked, Template, Assembly and so on).
- Superuser banner ("Superuser Mode") appears for `qa_admin` and covers part of the page; page objects must not assume the layout without it.

## 5. Pitfalls for the framework

1. The name "Stock" matches two tabs (top navigation and the part panel). Scope part-panel tab clicks to `[aria-label="panel-tabs-part"]` and use `getByRole("tab", name)` there. `getByLabel("nav-panel-part-stock")` does not match because that label sits on a container, not a form control.
2. The viewport matters. Below about 768 px wide the app switches to a phone layout (hamburger menu, stacked panels). The framework fixes the viewport at 1400x900.
3. Locator-based reads can hit strict-mode errors when two elements match; use scoped locators.
4. Toasts and the superuser banner can overlap controls; wait for the toast or dismiss it before clicking behind it.
5. The password toggle and hidden TOTP input on the login page must be left alone.

## 6. Left behind

One discovery part, `QA00000000-ui-discovery` (id 1276), created in the local instance. Its name matches the pattern used by `scripts/cleanup_leftovers.py`, which deactivates and then deletes matching parts, so the next cleanup run removes it. No demo data was touched.

## 7. Added during batches 2 and 3 (21 Dec 2026)

- **Pickers.** Category, default location and parent boxes are tree pickers. Options have the accessible name "Expand <name>", so match by substring. Child categories stay collapsed until you type in the box, so type the name to filter.
- **Category page.** Tabs: Category Details, Subcategories, Parts, Stock Items, Parameters, Parameter Templates (URLs `/web/part/category/<id>/details|subcategories|parts|parameters`). The "+" above the table has `aria-label=action-button-add-part-category` and pre-fills the current category as parent. The header menu `action-menu-category-actions` (two buttons share this label; the enabled one is first) has `-edit` and `-delete`.
- **Category form fields:** `tree-field-parent`, `text-field-name`, `text-field-description`, `tree-field-default_location`, `text-field-default_keywords`, `boolean-field-structural`.
- **After creating a category** the browser opens `/web/part/category/<id>/details`; breadcrumb links are `breadcrumb-<n>-<lower-case name>`.
- **Parametric view** is the second switch (`segmented-icon-control-parametric`) on a Parts panel; it adds one column per parameter template, headed `<template> [unit]`.
- **Part parameters** are created through `POST /api/parameter/` (`template`, `model_type: "part"`, `model_id`, `data`); templates through `POST /api/parameter/template/`.
- **Leftover from exploration:** parameter template `QA00000000U-ui-tpl` (id 22) and a few `QA00000000U-` parts and categories. The cleanup script removes the parts and categories; the template can be ignored or deleted by hand.

## 8. Added during batch 4 (21 Dec 2026)

- **Part tabs** are in `panel-tabs-part`. Plain part: Part Details, Stock, Allocations, Used In, Part Pricing, Suppliers, Purchase Orders, Related Parts, Parameters, Attachments, Notes. A template adds **Variants**. An assembly adds **Bill of Materials** and Build Orders; a testable part adds **Test Templates** and Test Results. A virtual part has no Stock tab, and the API refuses stock for it ("Stock item cannot be created for virtual parts").
- **Panel URLs:** details, stock, variants, related_parts, parameters, attachments, test_templates.
- **Part actions menu** (`action-menu-part-actions`): `-duplicate`, `-edit`, `-delete`. Delete has `data-disabled` while the part is active. The delete dialog has the buttons Cancel and Delete.
- **Add menus and buttons:** parameters `action-menu-add-parameters-create-parameter`; variants `action-menu-add-parts-create-part` (the Add Part form, pre-filled with the template's name and Variant Of); attachments `action-button-add-attachment` (hidden file input, comment `text-field-comment`); related parts `action-button-add-related-part` (field `related-field-part_2`); test templates `action-button-add-test-template` (`text-field-test_name`, `text-field-description`, `boolean-field-required`, `-requires_value`, `-requires_attachment`, `text-field-choices`, `boolean-field-enabled`).
- **Add Parameter form:** `related-field-template` (searchable), `text-field-data`, `text-field-note`.
- **Revisions:** the Details panel shows a selector `part-revision-select` when revisions exist. There is no Revisions tab.
- **Details rows** for attributes read "Active YES", "Template Part NO", and so on.
