package qa.components;

import com.microsoft.playwright.Locator;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.options.AriaRole;

/** The "Table Filters" drawer that opens from the filter button above a table. */
public final class FilterDrawer {

    private final Page page;

    public FilterDrawer(Page page) {
        this.page = page;
    }

    public FilterDrawer open() {
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("table-select-filters")).click();
        return this;
    }

    /**
     * Adds a yes/no filter. {@code label} is the name in the filter list (for example "Assembly"),
     * {@code apiKey} is the lower-case key used in the value box's label (for example "assembly").
     */
    public FilterDrawer addChoice(String label, String apiKey, String value) {
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("Add Filter")).click();
        page.getByPlaceholder("Select filter", new Page.GetByPlaceholderOptions().setExact(true)).click();
        page.getByRole(AriaRole.OPTION, new Page.GetByRoleOptions().setName(label).setExact(true)).click();
        page.getByLabel("choice-filter-" + apiKey, new Page.GetByLabelOptions().setExact(true)).click();
        page.getByRole(AriaRole.OPTION, new Page.GetByRoleOptions().setName(value).setExact(true)).click();
        return this;
    }

    public FilterDrawer clearAll() {
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("Clear Filters")).click();
        return this;
    }

    /** Closes the drawer if it is still open (clearing the filters may already have closed it). */
    public void close() {
        Locator closeButton = page.getByLabel("filter-drawer-close", new Page.GetByLabelOptions().setExact(true));
        if (closeButton.isVisible()) {
            closeButton.click();
        }
    }
}
