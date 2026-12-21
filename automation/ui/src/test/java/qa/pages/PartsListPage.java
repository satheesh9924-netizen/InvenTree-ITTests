package qa.pages;

import com.microsoft.playwright.Locator;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.options.AriaRole;
import qa.components.DataTable;
import qa.components.FilterDrawer;

/** A parts table: the top-level Parts list or the Parts tab of one category. */
public final class PartsListPage {

    private final Page page;
    public final DataTable table;
    public final FilterDrawer filters;

    public PartsListPage(Page page) {
        this.page = page;
        this.table = new DataTable(page);
        this.filters = new FilterDrawer(page);
    }

    /** Opens the Parts tab of a category. */
    public PartsListPage openCategory(int categoryId) {
        page.navigate("/web/part/category/" + categoryId + "/parts");
        table.waitUntilReady();
        return this;
    }

    /** Opens the top-level Parts list (all categories). */
    public PartsListPage openAll() {
        page.navigate("/web/part/category/index/parts");
        table.waitUntilReady();
        return this;
    }

    /** Parts > Add Parts > Create Part. Opens the form dialog. */
    public PartFormDialog openCreateForm() {
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("action-menu-add-parts")).click();
        page.getByRole(AriaRole.MENUITEM, new Page.GetByRoleOptions().setName("action-menu-add-parts-create-part")).click();
        return new PartFormDialog(page).waitUntilOpen();
    }

    /** Switches the Parts panel from the plain table to the parametric view (one column per parameter). */
    public PartsListPage showParametricView() {
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("segmented-icon-control-parametric")).click();
        return this;
    }

    /** Text anywhere in the parts panel, used to find a parameter column heading. */
    public Locator panelText(String text) {
        return page.locator("[aria-label='nav-panel-partcategory-parts']").getByText(text).first();
    }
}
