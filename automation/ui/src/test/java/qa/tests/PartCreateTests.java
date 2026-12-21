package qa.tests;

import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;
import static org.junit.jupiter.api.Assertions.assertEquals;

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
import qa.pages.PartsListPage;

class PartCreateTests extends UiTest {

    private static final Pattern PART_URL = Pattern.compile(".*/web/part/(\\d+)(/.*)?$");
    private static final String DUPLICATE_IPN_SETTING = "PART_ALLOW_DUPLICATE_IPN";

    /** Waits for the browser to open the new part's page and returns its id; the part is removed after the test. */
    private int newPartIdFromUrl() {
        assertThat(page).hasURL(PART_URL);
        Matcher m = PART_URL.matcher(page.url());
        if (!m.matches()) {
            throw new IllegalStateException("Not a part page: " + page.url());
        }
        int id = Integer.parseInt(m.group(1));
        cleanup.trackPart(id);
        return id;
    }

    private PartFormDialog openCreateForm() {
        return new PartsListPage(page).openAll().openCreateForm();
    }

    @Test
    @Case("UI-CRE-01")
    @Tag("P1")
    void createPartWithOnlyRequiredFields() {
        String categoryName = Names.of("cat");
        cleanup.category(categoryName, null);
        String name = Names.of("min");

        openCreateForm().name(name).category(categoryName).submit();

        int id = newPartIdFromUrl();
        PartDetailPage detail = new PartDetailPage(page).openDetails(id);
        assertThat(detail.detailRow("Name")).containsText(name);
        assertThat(detail.detailRow("Category")).containsText(categoryName);
    }

    @Test
    @Case("UI-CRE-02")
    @Tag("P1")
    void createPartWithEveryOptionalFieldFilled() {
        String categoryName = Names.of("cat");
        cleanup.category(categoryName, null);
        String locationName = Names.of("loc");
        int locationId = cleanup.location(locationName);
        String name = Names.of("full");

        openCreateForm().name(name).description("Full description").ipn("IPN-" + name).revision("B")
                .keywords("one two").link("https://example.com/full").units("mm").category(categoryName)
                .defaultLocation(locationName).minimumStock("5").submit();

        int id = newPartIdFromUrl();
        PartDetailPage detail = new PartDetailPage(page).openDetails(id);
        assertThat(detail.detailRow("Name")).containsText(name);
        assertThat(detail.detailRow("Description")).containsText("Full description");
        assertThat(detail.detailRow("IPN")).containsText("IPN-" + name);
        assertThat(detail.detailRow("Revision")).containsText("B");
        assertThat(detail.detailRow("Keywords")).containsText("one two");
        assertThat(detail.detailRow("Link")).containsText("https://example.com/full");
        assertThat(detail.detailRow("Units")).containsText("mm");
        assertThat(detail.detailRow("Category")).containsText(categoryName);
        // The default location and the minimum stock are checked through the API as well: the details panel
        // layout for them was not mapped, and the stored values are what matters.
        var stored = api.getObject("/api/part/" + id + "/", Map.of());
        assertEquals(locationId, stored.get("default_location").getAsInt());
        assertEquals(5, (int) stored.get("minimum_stock").getAsDouble());
    }

    @Test
    @Case("UI-CRE-03")
    @Tag("P1")
    void submitWithRequiredFieldsEmptyShowsErrorsAndCreatesNothing() {
        int before = api.countParts(Map.of());

        PartFormDialog form = openCreateForm();
        form.submit();

        assertThat(form.dialog()).isVisible();
        assertThat(form.dialog()).containsText("This field is required");
        assertThat(form.dialog()).containsText("Errors exist for one or more form fields");
        assertEquals(before, api.countParts(Map.of()));
    }

    @Test
    @Case("UI-NEG-03")
    @Tag("P1")
    void samePartNameIpnAndRevisionIsRejected() {
        String name = Names.of("same");
        String ipn = "IPN-" + name;
        cleanup.part(new PartData(name).ipn(ipn).revision("A").toJson());

        PartFormDialog form = openCreateForm();
        form.name(name).ipn(ipn).revision("A").submit();

        assertThat(form.dialog()).isVisible();
        assertThat(form.dialog()).containsText("must make a unique set");
        assertEquals(1, api.countParts(Map.of("name_regex", "^" + name + "$")));
    }

    @Test
    @Case("UI-NEG-01")
    @Tag("P1")
    void duplicateIpnIsAcceptedWhenTheSettingAllowsIt() {
        useDuplicateIpnSetting("True");
        String ipn = "IPN-" + Names.of("dup");
        cleanup.part(new PartData(Names.of("first")).ipn(ipn).toJson());
        String secondName = Names.of("second");

        openCreateForm().name(secondName).ipn(ipn).submit();

        newPartIdFromUrl();
        assertEquals(2, api.countParts(Map.of("IPN", ipn)));
    }

    @Test
    @Case("UI-NEG-02")
    @Tag("P1")
    void duplicateIpnIsRejectedWhenTheSettingForbidsIt() {
        useDuplicateIpnSetting("False");
        String ipn = "IPN-" + Names.of("dup");
        cleanup.part(new PartData(Names.of("first")).ipn(ipn).toJson());

        PartFormDialog form = openCreateForm();
        form.name(Names.of("second")).ipn(ipn).submit();

        assertThat(form.dialog()).isVisible();
        assertThat(form.dialog()).containsText(Pattern.compile("IPN", Pattern.CASE_INSENSITIVE));
        assertEquals(1, api.countParts(Map.of("IPN", ipn)));
    }

    /** Sets the global duplicate-IPN setting for this test and puts the original value back afterwards. */
    private void useDuplicateIpnSetting(String value) {
        String original = api.globalSetting(DUPLICATE_IPN_SETTING);
        cleanup.onCleanup(() -> api.setGlobalSetting(DUPLICATE_IPN_SETTING, original));
        api.setGlobalSetting(DUPLICATE_IPN_SETTING, value);
    }
}
