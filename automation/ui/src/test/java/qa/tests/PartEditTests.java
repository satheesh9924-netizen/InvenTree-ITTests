package qa.tests;

import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonObject;
import java.util.Map;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import qa.core.Case;
import qa.core.UiTest;
import qa.data.Names;
import qa.data.PartData;
import qa.pages.PartDetailPage;
import qa.pages.PartFormDialog;
import qa.pages.PartPanels;

/** Edit, delete and the part attributes (active, template, virtual, units). */
class PartEditTests extends UiTest {

    @Test
    @Case("UI-DET-03")
    @Tag("P1")
    void editPartDescription() {
        int id = cleanup.part(new PartData(Names.of("edit")).toJson());
        PartDetailPage detail = new PartDetailPage(page).openDetails(id);

        PartFormDialog form = new PartPanels(page).openEditForm();
        form.description("Changed by the UI test");
        form.submit();

        assertThat(form.dialog()).isHidden();
        assertThat(detail.detailRow("Description")).containsText("Changed by the UI test");
    }

    @Test
    @Case("UI-DET-04")
    @Tag("P1")
    void deleteAnInactivePart() {
        int id = cleanup.part(new PartData(Names.of("delete")).active(false).toJson());
        new PartDetailPage(page).openDetails(id);

        new PartPanels(page).chooseFromMenu("action-menu-part-actions", "-delete");
        page.getByRole(com.microsoft.playwright.options.AriaRole.DIALOG)
                .getByRole(com.microsoft.playwright.options.AriaRole.BUTTON,
                        new com.microsoft.playwright.Locator.GetByRoleOptions().setName("Delete").setExact(true))
                .click();

        page.waitForURL(url -> !url.contains("/web/part/" + id));
        assertEquals(404, api.getStatus("/api/part/" + id + "/"));
    }

    @Test
    @Case("UI-DET-05")
    @Tag("P2")
    void lockedPartCannotBeDeleted() {
        int id = cleanup.part(new PartData(Names.of("locked")).active(false).locked(true).toJson());
        // Runs before the part removal (newest first): unlock so the cleanup can delete it.
        cleanup.onCleanup(() -> {
            JsonObject unlock = new JsonObject();
            unlock.addProperty("locked", false);
            api.patch("/api/part/" + id + "/", unlock);
        });
        new PartDetailPage(page).openDetails(id);

        var item = new PartPanels(page).deleteMenuItem();
        // Refused means either the menu item is disabled or the server rejects the request; both leave the part in place.
        if (item.getAttribute("data-disabled") == null) {
            item.click();
            page.getByRole(com.microsoft.playwright.options.AriaRole.DIALOG)
                    .getByRole(com.microsoft.playwright.options.AriaRole.BUTTON,
                            new com.microsoft.playwright.Locator.GetByRoleOptions().setName("Delete").setExact(true))
                    .click();
            page.waitForTimeout(1000);
        }
        assertEquals(200, api.getStatus("/api/part/" + id + "/"), "the locked part must still exist");
    }

    @Test
    @Case("UI-ATT-19")
    @Tag("P1")
    void partIsActiveByDefault() {
        int id = cleanup.part(new PartData(Names.of("active")).toJson());

        PartDetailPage detail = new PartDetailPage(page).openDetails(id);

        // The page shows "Yes" and styles it as upper case, so the text is matched without regard to case.
        assertThat(detail.detailRow("Active")).containsText(java.util.regex.Pattern.compile("yes", java.util.regex.Pattern.CASE_INSENSITIVE));
    }

    @Test
    @Case("UI-ATT-01")
    @Tag("P1")
    void virtualPartHasNoStockTabAndRefusesStock() {
        int id = cleanup.part(new PartData(Names.of("virtual")).virtual(true).toJson());
        new PartDetailPage(page).openDetails(id);
        PartPanels panels = new PartPanels(page);

        assertThat(panels.tab("Part Details")).isVisible();
        assertThat(panels.tab("Stock")).hasCount(0);
        JsonObject stock = new JsonObject();
        stock.addProperty("part", id);
        stock.addProperty("quantity", 1);
        assertEquals(400, api.postStatus("/api/stock/", stock));
    }

    @Test
    @Case("UI-ATT-04")
    @Tag("P1")
    void turningTemplateOnAddsTheVariantsTab() {
        int id = cleanup.part(new PartData(Names.of("tplon")).toJson());
        new PartDetailPage(page).openDetails(id);
        PartPanels panels = new PartPanels(page);
        assertThat(panels.tab("Variants")).hasCount(0);

        PartFormDialog form = panels.openEditForm();
        form.switchOn("is_template");
        form.submit();

        assertThat(form.dialog()).isHidden();
        assertThat(panels.tab("Variants")).isVisible();
    }

    @Test
    @Case("UI-UOM-02")
    @Tag("P1")
    void setAPhysicalUnit() {
        int id = cleanup.part(new PartData(Names.of("unit")).toJson());
        PartDetailPage detail = new PartDetailPage(page).openDetails(id);

        PartFormDialog form = new PartPanels(page).openEditForm();
        form.units("m");
        form.submit();

        assertThat(form.dialog()).isHidden();
        assertThat(detail.detailRow("Units")).containsText("m");
        assertEquals("m", api.getObject("/api/part/" + id + "/", Map.of()).get("units").getAsString());
    }

    @Test
    @Case("UI-UOM-03")
    @Tag("P1")
    void unitIsCaseSensitive() {
        int id = cleanup.part(new PartData(Names.of("case")).toJson());
        PartDetailPage detail = new PartDetailPage(page).openDetails(id);
        PartFormDialog form = new PartPanels(page).openEditForm();

        form.units("kg");
        form.submit();
        assertThat(form.dialog()).isHidden();
        assertThat(detail.detailRow("Units")).containsText("kg");

        PartFormDialog second = new PartPanels(page).openEditForm();
        second.units("KG");
        second.submit();

        // Give the server time to answer before checking: a refused save leaves the form open.
        page.waitForTimeout(2000);
        // The form stays open and the stored unit is unchanged.
        assertThat(second.dialog()).isVisible();
        assertEquals("kg", api.getObject("/api/part/" + id + "/", Map.of()).get("units").getAsString());
        assertTrue(second.dialog().innerText().length() > 0);
    }
}
