package qa.pages;

import com.microsoft.playwright.Locator;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.options.AriaRole;

/**
 * The tabs of a part page (Stock, Variants, Parameters, ...), the Part actions menu and the "add" menus.
 * Panel names are the last part of the URL: details, stock, variants, related_parts, parameters, attachments,
 * test_templates, bom. See docs/ui-discovery.md.
 */
public final class PartPanels {

    private final Page page;

    public PartPanels(Page page) {
        this.page = page;
    }

    public PartPanels open(int partId, String panel) {
        page.navigate("/web/part/" + partId + "/" + panel);
        page.waitForURL("**/web/part/" + partId + "/" + panel);
        return this;
    }

    /** A tab in the part's own tab list (the page also has a top-level "Stock" link, so the list is scoped). */
    public Locator tab(String name) {
        return page.locator("[aria-label='panel-tabs-part']")
                .getByRole(AriaRole.TAB, new Locator.GetByRoleOptions().setName(name).setExact(true));
    }

    private Locator button(String label) {
        return page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName(label).setExact(true));
    }

    /** Opens a menu button and chooses an item, for example ("action-menu-part-actions", "-edit"). */
    public void chooseFromMenu(String menu, String itemSuffix) {
        button(menu).first().click();
        page.getByRole(AriaRole.MENUITEM, new Page.GetByRoleOptions().setName(menu + itemSuffix)).click();
    }

    /** Opens a menu button whose items have no labels of their own and chooses the first item. */
    public void chooseFirstItem(String menu) {
        button(menu).first().click();
        page.getByRole(AriaRole.MENUITEM).first().click();
    }

    /** Part actions > Edit. */
    public PartFormDialog openEditForm() {
        chooseFromMenu("action-menu-part-actions", "-edit");
        return new PartFormDialog(page).waitUntilOpen();
    }

    /** Part actions > Duplicate. The form is the Add Part form pre-filled with the original's values. */
    public PartFormDialog openDuplicateForm() {
        chooseFromMenu("action-menu-part-actions", "-duplicate");
        return new PartFormDialog(page).waitUntilOpen();
    }

    /** The Delete item of the Part actions menu; the menu is left open so the caller can inspect it. */
    public Locator deleteMenuItem() {
        button("action-menu-part-actions").first().click();
        return page.getByRole(AriaRole.MENUITEM, new Page.GetByRoleOptions().setName("action-menu-part-actions-delete"));
    }

    /** Clicks a plain toolbar button such as action-button-add-attachment. */
    public void clickButton(String label) {
        button(label).click();
    }

    /** Picks an option in a searchable list field (aria-label like related-field-template) by typing part of its name. */
    public void pick(String fieldLabel, String text) {
        Locator field = page.getByLabel(fieldLabel, new Page.GetByLabelOptions().setExact(true));
        field.click();
        field.fill(text);
        page.getByRole(AriaRole.OPTION, new Page.GetByRoleOptions().setName(text)).first().click();
    }

    public Locator dialog() {
        return page.getByRole(AriaRole.DIALOG);
    }

    public Locator dialogField(String label) {
        return dialog().getByLabel(label, new Locator.GetByLabelOptions().setExact(true));
    }

    public void submitDialog() {
        dialog().getByRole(AriaRole.BUTTON, new Locator.GetByRoleOptions().setName("Submit").setExact(true)).click();
    }
}
