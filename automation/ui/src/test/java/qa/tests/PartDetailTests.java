package qa.tests;

import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;

import java.util.regex.Pattern;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import qa.core.Case;
import qa.core.UiTest;
import qa.data.Names;
import qa.data.PartData;
import qa.pages.PartDetailPage;

class PartDetailTests extends UiTest {

    @Test
    @Case("UI-DET-01")
    @Tag("P1")
    void partDetailsPanelShowsTheEnteredValues() {
        String name = Names.of("detail");
        int id = cleanup.part(new PartData(name).ipn("IPN-" + name).revision("A")
                .keywords("alpha beta").link("https://example.com/parts").units("mm").toJson());

        PartDetailPage detail = new PartDetailPage(page).openDetails(id);

        assertThat(detail.detailRow("Name")).containsText(name);
        assertThat(detail.detailRow("IPN")).containsText("IPN-" + name);
        assertThat(detail.detailRow("Description")).containsText("UI test part");
        assertThat(detail.detailRow("Revision")).containsText("A");
        assertThat(detail.detailRow("Units")).containsText("mm");
        assertThat(detail.detailRow("Keywords")).containsText("alpha beta");
        assertThat(detail.detailRow("Link")).containsText("https://example.com/parts");
        assertThat(detail.detailRow("Creation Date")).containsText(Pattern.compile("\\d{4}-\\d{2}-\\d{2}"));
        assertThat(detail.detailRow("Created By")).containsText(Pattern.compile(cfg.adminUser, Pattern.CASE_INSENSITIVE));
    }

    @Test
    @Case("UI-DET-02")
    @Tag("P2")
    void categoryBreadcrumbLinksOpenEachLevel() {
        int top = cleanup.category(Names.of("top"), null);
        int sub = cleanup.category(Names.of("sub"), top);
        int part = cleanup.part(new PartData(Names.of("nested")).category(sub).toJson());

        PartDetailPage detail = new PartDetailPage(page).openDetails(part);

        // Parts, top-level category, sub-category
        assertThat(detail.breadcrumbLinks()).hasCount(3);

        detail.breadcrumbLinks().nth(1).click();
        assertThat(page).hasURL(Pattern.compile(".*/web/part/category/" + top + "(/.*)?$"));

        detail.openDetails(part);
        detail.breadcrumbLinks().nth(2).click();
        assertThat(page).hasURL(Pattern.compile(".*/web/part/category/" + sub + "(/.*)?$"));
    }
}
