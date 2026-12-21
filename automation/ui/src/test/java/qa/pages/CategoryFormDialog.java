package qa.pages;

import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;

import com.microsoft.playwright.Locator;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.options.AriaRole;

/** The "New Part Category" and "Edit Part Category" forms (dialogs). */
public final class CategoryFormDialog {

    private final Page page;

    public CategoryFormDialog(Page page) {
        this.page = page;
    }

    public Locator dialog() {
        return page.getByRole(AriaRole.DIALOG);
    }

    public CategoryFormDialog waitUntilOpen() {
        assertThat(dialog()).isVisible();
        assertThat(field("text-field-name")).isVisible();
        return this;
    }

    private Locator field(String label) {
        return page.getByLabel(label, new Page.GetByLabelOptions().setExact(true));
    }

    public CategoryFormDialog name(String value) {
        field("text-field-name").fill(value);
        return this;
    }

    /** Chooses the parent. The list is filtered by typing, because child categories are collapsed until searched for. */
    public CategoryFormDialog parent(String name) {
        field("tree-field-parent").click();
        field("tree-field-parent").fill(name);
        page.getByRole(AriaRole.OPTION, new Page.GetByRoleOptions().setName(name)).click();
        return this;
    }

    public void submit() {
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("Submit").setExact(true)).click();
    }
}
