package qa.components;

import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;

import com.microsoft.playwright.Locator;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.options.AriaRole;

/** The InvenTree table toolbar and rows. Labels come from the aria-labels listed in docs/ui-discovery.md. */
public final class DataTable {

    private final Page page;

    public DataTable(Page page) {
        this.page = page;
    }

    public Locator searchBox() {
        return page.getByLabel("table-search-input", new Page.GetByLabelOptions().setExact(true));
    }

    public void waitUntilReady() {
        assertThat(searchBox()).isVisible();
    }

    public void searchFor(String text) {
        searchBox().fill(text);
    }

    /** Table rows whose text contains the given text. Header and "no records" rows never match a unique name. */
    public Locator rows(String containing) {
        return page.getByRole(AriaRole.ROW).filter(new Locator.FilterOptions().setHasText(containing));
    }
}
