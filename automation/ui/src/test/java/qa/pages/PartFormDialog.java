package qa.pages;

import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;

import com.microsoft.playwright.Locator;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.options.AriaRole;

/** The "Add Part" form (a dialog). Field boxes carry aria-labels like text-field-name; see docs/ui-discovery.md. */
public final class PartFormDialog {

    private final Page page;

    public PartFormDialog(Page page) {
        this.page = page;
    }

    public Locator dialog() {
        return page.getByRole(AriaRole.DIALOG);
    }

    public PartFormDialog waitUntilOpen() {
        assertThat(dialog()).isVisible();
        assertThat(field("text-field-name")).isVisible();
        return this;
    }

    private Locator field(String label) {
        return page.getByLabel(label, new Page.GetByLabelOptions().setExact(true));
    }

    public PartFormDialog name(String value) {
        field("text-field-name").fill(value);
        return this;
    }

    public PartFormDialog ipn(String value) {
        field("text-field-IPN").fill(value);
        return this;
    }

    public PartFormDialog description(String value) {
        field("text-field-description").fill(value);
        return this;
    }

    public PartFormDialog revision(String value) {
        field("text-field-revision").fill(value);
        return this;
    }

    public PartFormDialog keywords(String value) {
        field("text-field-keywords").fill(value);
        return this;
    }

    public PartFormDialog units(String value) {
        field("text-field-units").fill(value);
        return this;
    }

    public PartFormDialog link(String value) {
        field("text-field-link").fill(value);
        return this;
    }

    public PartFormDialog minimumStock(String value) {
        field("number-field-minimum_stock").fill(value);
        return this;
    }

    /** Picks a category from the tree list. The option's accessible name is "Expand <name>", so a substring match is used. */
    public PartFormDialog category(String name) {
        field("tree-field-category").click();
        page.getByRole(AriaRole.OPTION, new Page.GetByRoleOptions().setName(name)).click();
        return this;
    }

    public PartFormDialog defaultLocation(String name) {
        field("tree-field-default_location").click();
        page.getByRole(AriaRole.OPTION, new Page.GetByRoleOptions().setName(name)).click();
        return this;
    }

    /** Switches a yes/no attribute on, for example "is_template" or "virtual" (field boolean-field-is_template). */
    public PartFormDialog switchOn(String attribute) {
        field("boolean-field-" + attribute).setChecked(true, new Locator.SetCheckedOptions().setForce(true));
        return this;
    }

    /**
     * Fills the "Revision Of" list: types the search text, then picks the option that contains optionText.
     * An option reads "name | revision" (or only the name when the part has no revision).
     */
    public PartFormDialog revisionOf(String search, String optionText) {
        Locator f = field("related-field-revision_of");
        f.click();
        f.fill(search);
        page.getByRole(AriaRole.OPTION).filter(new Locator.FilterOptions().setHasText(optionText)).first().click();
        return this;
    }

    /** Switches a yes/no attribute off, for example "active". */
    public PartFormDialog switchOff(String attribute) {
        field("boolean-field-" + attribute).setChecked(false, new Locator.SetCheckedOptions().setForce(true));
        return this;
    }

    public void submit() {
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("Submit").setExact(true)).click();
    }

    public void cancel() {
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("Cancel").setExact(true)).click();
    }
}
