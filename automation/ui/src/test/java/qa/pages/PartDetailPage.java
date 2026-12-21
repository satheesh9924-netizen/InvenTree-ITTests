package qa.pages;

import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;

import com.microsoft.playwright.Locator;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.options.AriaRole;
import java.util.regex.Pattern;

/** The detail page of one part. InvenTree reopens the last-used panel, so tests always open the panel they need. */
public final class PartDetailPage {

    private final Page page;

    public PartDetailPage(Page page) {
        this.page = page;
    }

    /** Opens the Part Details panel of the given part. */
    public PartDetailPage openDetails(int partId) {
        page.navigate("/web/part/" + partId + "/details");
        assertThat(detailsPanel()).isVisible();
        return this;
    }

    private Locator detailsPanel() {
        return page.locator("[aria-label='nav-panel-part-details']");
    }

    /**
     * The row of the details table that starts with the given label, for example "IPN" or "Units".
     * The label must be plain letters and spaces: Playwright runs the pattern as a JavaScript regex,
     * which does not understand Java's Pattern.quote.
     */
    public Locator detailRow(String label) {
        return detailsPanel().getByRole(AriaRole.ROW)
                .filter(new Locator.FilterOptions().setHasText(Pattern.compile("^\\s*" + label, Pattern.CASE_INSENSITIVE)));
    }

    /** Links in the breadcrumb bar above the page title: Parts, then each category level. */
    public Locator breadcrumbLinks() {
        return page.getByTestId("breadcrumb-list").getByRole(AriaRole.LINK);
    }
}
