package qa.tests;

import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;
import static org.junit.jupiter.api.Assertions.assertEquals;

import com.microsoft.playwright.options.AriaRole;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import qa.core.Case;
import qa.core.UiTest;
import qa.data.Names;
import qa.data.PartData;
import qa.pages.PartPanels;

/** The tabs of the part page: parameters, variants, revisions, attachments, related parts, test templates, visibility. */
class PartTabsTests extends UiTest {

    @Test
    @Case("UI-DET-18")
    @Tag("P1")
    void addAParameterToAPart() {
        String template = Names.of("param");
        cleanup.parameterTemplate(template, "mm");
        int id = cleanup.part(new PartData(Names.of("withparam")).toJson());
        PartPanels panels = new PartPanels(page).open(id, "parameters");

        panels.chooseFromMenu("action-menu-add-parameters", "-create-parameter");
        panels.pick("related-field-template", template);
        panels.dialogField("text-field-data").fill("42");
        panels.submitDialog();

        assertThat(panels.dialog()).isHidden();
        assertThat(page.getByRole(AriaRole.ROW).filter(new com.microsoft.playwright.Locator.FilterOptions().setHasText(template)))
                .containsText("42");
    }

    @Test
    @Case("UI-DET-21")
    @Tag("P1")
    void createAVariantOfATemplate() {
        int template = cleanup.part(new PartData(Names.of("template")).template(true).toJson());
        String name = Names.of("variant");
        PartPanels panels = new PartPanels(page).open(template, "variants");

        panels.chooseFromMenu("action-menu-add-parts", "-create-part");
        panels.dialogField("text-field-name").fill(name);
        panels.submitDialog();

        assertThat(panels.dialog()).isHidden();
        cleanup.trackPart(api.partIdByName(name));
        panels.open(template, "variants");
        assertThat(page.getByRole(AriaRole.ROW).filter(new com.microsoft.playwright.Locator.FilterOptions().setHasText(name)))
                .hasCount(1);
    }

    @Test
    @Case("UI-DET-22")
    @Tag("P1")
    void revisionSelectorListsAllRevisions() {
        String name = Names.of("rev");
        int a = cleanup.part(new PartData(name).revision("A").toJson());
        cleanup.part(new PartData(name).revision("B").revisionOf(a).toJson());
        new PartPanels(page).open(a, "details");

        var selector = page.locator("[aria-label='part-revision-select']").first();
        // The labelled element is a tiny hidden input of the select widget; focus it and open the list with the keyboard.
        selector.focus();
        page.keyboard().press("ArrowDown");

        // The selector shows the open revision as its value and lists the other revisions as options.
        assertThat(page.getByRole(AriaRole.OPTION)).hasCount(1);
        assertThat(page.getByRole(AriaRole.OPTION)).containsText("| B");
    }

    @Test
    @Case("UI-DET-23")
    @Tag("P1")
    void attachTwoFilesToAPart(@TempDir Path dir) throws IOException {
        int id = cleanup.part(new PartData(Names.of("attach")).toJson());
        String first = Names.of("file") + ".txt";
        String second = Names.of("file") + ".txt";
        PartPanels panels = new PartPanels(page).open(id, "attachments");

        for (String file : new String[] {first, second}) {
            Path path = dir.resolve(file);
            Files.writeString(path, "attachment " + file);
            panels.clickButton("action-button-add-attachment");
            panels.dialog().locator("input[type=file]").setInputFiles(path);
            panels.submitDialog();
            assertThat(panels.dialog()).isHidden();
        }

        for (String file : new String[] {first, second}) {
            var row = page.getByRole(AriaRole.ROW).filter(new com.microsoft.playwright.Locator.FilterOptions().setHasText(file));
            assertThat(row).hasCount(1);
            assertThat(row.locator("a").first()).isVisible();
        }
    }

    @Test
    @Case("UI-DET-25")
    @Tag("P1")
    void relatedPartsAreShownOnBothParts() {
        String nameA = Names.of("relA");
        String nameB = Names.of("relB");
        int a = cleanup.part(new PartData(nameA).toJson());
        int b = cleanup.part(new PartData(nameB).toJson());
        PartPanels panels = new PartPanels(page).open(a, "related_parts");

        panels.clickButton("action-button-add-related-part");
        panels.pick("related-field-part_2", nameB);
        panels.submitDialog();

        assertThat(panels.dialog()).isHidden();
        var rowB = page.getByRole(AriaRole.ROW).filter(new com.microsoft.playwright.Locator.FilterOptions().setHasText(nameB));
        assertThat(rowB).hasCount(1);
        panels.open(b, "related_parts");
        var rowA = page.getByRole(AriaRole.ROW).filter(new com.microsoft.playwright.Locator.FilterOptions().setHasText(nameA));
        assertThat(rowA).hasCount(1);
    }

    @Test
    @Case("UI-DET-28")
    @Tag("P1")
    void addATestTemplateAndSeeTheGeneratedKey() {
        int id = cleanup.part(new PartData(Names.of("testable")).testable(true).toJson());
        PartPanels panels = new PartPanels(page).open(id, "test_templates");

        panels.clickButton("action-button-add-test-template");
        panels.dialogField("text-field-test_name").fill("Torque Test");
        panels.dialogField("text-field-description").fill("Checks the torque");
        panels.dialogField("boolean-field-required").setChecked(true, new com.microsoft.playwright.Locator.SetCheckedOptions().setForce(true));
        panels.submitDialog();

        assertThat(panels.dialog()).isHidden();
        assertThat(page.getByRole(AriaRole.ROW).filter(new com.microsoft.playwright.Locator.FilterOptions().setHasText("Torque Test")))
                .hasCount(1);
        var templates = api.getObject("/api/part/test-template/", Map.of("part", String.valueOf(id), "limit", "10"));
        assertEquals("torquetest", templates.getAsJsonArray("results").get(0).getAsJsonObject().get("key").getAsString());
    }

    @Test
    @Case("UI-DET-33")
    @Tag("P1")
    void variantsTabIsOnlyForTemplates() {
        int template = cleanup.part(new PartData(Names.of("istpl")).template(true).toJson());
        int plain = cleanup.part(new PartData(Names.of("notpl")).toJson());
        PartPanels panels = new PartPanels(page);

        panels.open(template, "details");
        assertThat(panels.tab("Variants")).isVisible();
        panels.open(plain, "details");
        assertThat(panels.tab("Part Details")).isVisible();
        assertThat(panels.tab("Variants")).hasCount(0);
    }

    @Test
    @Case("UI-DET-35")
    @Tag("P1")
    void billOfMaterialsTabIsOnlyForAssemblies() {
        int assembly = cleanup.part(new PartData(Names.of("isasm")).assembly(true).toJson());
        int plain = cleanup.part(new PartData(Names.of("noasm")).toJson());
        PartPanels panels = new PartPanels(page);

        panels.open(assembly, "details");
        assertThat(panels.tab("Bill of Materials")).isVisible();
        panels.open(plain, "details");
        assertThat(panels.tab("Part Details")).isVisible();
        assertThat(panels.tab("Bill of Materials")).hasCount(0);
    }
}
