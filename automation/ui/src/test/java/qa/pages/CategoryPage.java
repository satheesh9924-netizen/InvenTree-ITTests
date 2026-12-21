package qa.pages;

import com.microsoft.playwright.Locator;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.options.AriaRole;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import qa.components.DataTable;

/** A part category page, or the top-level "index" category. Panels have their own URLs. */
public final class CategoryPage {

    private static final Pattern CATEGORY_URL = Pattern.compile(".*/web/part/category/(\\d+)(/.*)?$");

    private final Page page;
    public final DataTable table;

    public CategoryPage(Page page) {
        this.page = page;
        this.table = new DataTable(page);
    }

    /** Opens the Subcategories panel of a category. */
    public CategoryPage openSubcategories(int categoryId) {
        page.navigate("/web/part/category/" + categoryId + "/subcategories");
        table.waitUntilReady();
        return this;
    }

    /** Opens the Subcategories panel of the top level (all top-level categories). */
    public CategoryPage openTopLevel() {
        page.navigate("/web/part/category/index/subcategories");
        table.waitUntilReady();
        return this;
    }

    /** The "+" button above the subcategory table. Opens the New Part Category form (parent is pre-filled on a category page). */
    public CategoryFormDialog openAddCategoryForm() {
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("action-button-add-part-category")).click();
        return new CategoryFormDialog(page).waitUntilOpen();
    }

    /** Category actions menu in the page header, then Edit. */
    public CategoryFormDialog openEditForm() {
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("action-menu-category-actions")).first().click();
        page.getByRole(AriaRole.MENUITEM, new Page.GetByRoleOptions().setName("action-menu-category-actions-edit")).click();
        return new CategoryFormDialog(page).waitUntilOpen();
    }

    /**
     * Waits for the browser to open a category page other than {@code previousId} and returns the new id.
     * Pass the id of the page the form was opened from (or -1 from the top level).
     */
    public int newCategoryIdFromUrl(int previousId) {
        page.waitForURL(url -> {
            Matcher m = CATEGORY_URL.matcher(url);
            return m.matches() && Integer.parseInt(m.group(1)) != previousId;
        });
        Matcher m = CATEGORY_URL.matcher(page.url());
        if (!m.matches()) {
            throw new IllegalStateException("Not a category page: " + page.url());
        }
        return Integer.parseInt(m.group(1));
    }

    /** Links in the breadcrumb bar: Parts, then each category level. */
    public Locator breadcrumbLinks() {
        return page.getByTestId("breadcrumb-list").getByRole(AriaRole.LINK);
    }
}
