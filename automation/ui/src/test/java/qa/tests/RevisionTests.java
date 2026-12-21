package qa.tests;

import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;
import static org.junit.jupiter.api.Assertions.assertEquals;

import com.google.gson.JsonObject;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import qa.core.Case;
import qa.core.UiTest;
import qa.data.Names;
import qa.data.PartData;
import qa.pages.PartDetailPage;
import qa.pages.PartFormDialog;
import qa.pages.PartPanels;

/**
 * Part revisions. A revision is a second part record with the same name and a different revision code,
 * linked to the original through "Revision Of". UI-REV-07 (circular chain) and UI-REV-13 / UI-NEG-11 (revision of a
 * revision) are not automated: the instance accepts both, which is recorded as findings F-2 and F-3 in
 * docs/findings.md, with the manual steps in test-cases/ui-manual-tests.md.
 */
class RevisionTests extends UiTest {

    private static final Pattern PART_URL = Pattern.compile(".*/web/part/(\\d+)(/.*)?$");

    /** Waits until the browser shows a part page other than {@code previous} and returns its id. */
    private int partIdFromUrl(int previous) {
        page.waitForURL(url -> {
            Matcher m = PART_URL.matcher(url);
            return m.matches() && Integer.parseInt(m.group(1)) != previous;
        });
        Matcher m = PART_URL.matcher(page.url());
        if (!m.matches()) {
            throw new IllegalStateException("Not a part page: " + page.url());
        }
        return Integer.parseInt(m.group(1));
    }

    private int revisionOf(int id) {
        var v = api.getObject("/api/part/" + id + "/", Map.of()).get("revision_of");
        return v.isJsonNull() ? -1 : v.getAsInt();
    }

    @Test
    @Case("UI-REV-01")
    @Tag("P1")
    void createARevisionWithDuplicatePart() {
        String name = Names.of("rev");
        int original = cleanup.part(new PartData(name).toJson());
        new PartDetailPage(page).openDetails(original);

        PartFormDialog form = new PartPanels(page).openDuplicateForm();
        form.revision("B").revisionOf(name, name).submit();

        int created = partIdFromUrl(original);
        cleanup.trackPart(created);
        PartDetailPage detail = new PartDetailPage(page).openDetails(created);
        assertThat(detail.detailRow("Revision\\s*B")).isVisible();
        assertEquals(original, revisionOf(created));
    }

    @Test
    @Case("UI-REV-03")
    @Tag("P1")
    void originalStockIsUnaffectedByANewRevision() {
        String name = Names.of("revstock");
        int original = cleanup.part(new PartData(name).toJson());
        int stock = api.createStock(original, 5);
        cleanup.onCleanup(() -> api.delete("/api/stock/" + stock + "/", null));
        new PartDetailPage(page).openDetails(original);

        PartFormDialog form = new PartPanels(page).openDuplicateForm();
        form.revision("B").revisionOf(name, name).submit();

        int created = partIdFromUrl(original);
        cleanup.trackPart(created);
        assertEquals(1, api.countStock(original), "the stock stays on the original part");
        assertEquals(0, api.countStock(created), "the new revision starts with no stock");
    }

    @Test
    @Case("UI-REV-06")
    @Tag("P1")
    void partCannotBeARevisionOfItself() {
        String name = Names.of("self");
        int id = cleanup.part(new PartData(name).revision("A").toJson());
        new PartDetailPage(page).openDetails(id);

        PartFormDialog form = new PartPanels(page).openEditForm();
        form.revisionOf(name, name + " | A").submit();

        assertThat(form.dialog()).isVisible();
        assertThat(form.dialog()).containsText("cannot be a revision of itself");
        assertEquals(-1, revisionOf(id));
    }

    @Test
    @Case("UI-REV-08")
    @Tag("P1")
    void revisionCodeMustBeUniquePerOriginalPart() {
        String name = Names.of("dupcode");
        int a = cleanup.part(new PartData(name).revision("A").toJson());
        cleanup.part(new PartData(name).revision("B").revisionOf(a).toJson());
        new PartDetailPage(page).openDetails(a);

        PartFormDialog form = new PartPanels(page).openDuplicateForm();
        form.revision("B").revisionOf(name, name + " | A").submit();

        assertThat(form.dialog()).isVisible();
        assertThat(form.dialog()).containsText("must make a unique set");
        assertEquals(2, api.countParts(Map.of("search", name)), "only the original two parts exist");
    }

}
