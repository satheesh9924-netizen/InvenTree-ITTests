package qa.tests;

import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;
import static org.junit.jupiter.api.Assertions.assertEquals;

import com.microsoft.playwright.Locator;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.options.AriaRole;
import java.util.Map;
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
import qa.pages.PartsListPage;

/**
 * Three cross-functional flows. Each follows one part through several screens and modules:
 * A: part, stock items, totals. B: assembly, bill of materials. C: active part to inactive part, and the
 * places an inactive part can no longer be chosen (bill of materials, purchase order).
 */
class FlowTests extends UiTest {

    private static final Pattern NO = Pattern.compile("no", Pattern.CASE_INSENSITIVE);

    private Locator row(String text) {
        return page.getByRole(AriaRole.ROW).filter(new Locator.FilterOptions().setHasText(text));
    }

    private Locator dialogButton(String name) {
        return page.getByRole(AriaRole.DIALOG)
                .getByRole(AriaRole.BUTTON, new Locator.GetByRoleOptions().setName(name).setExact(true));
    }

    @Test
    @Case({"UI-DET-08", "UI-DET-09"})
    @Tag("P1")
    void flowA_partWithStockItemsAndTotals() {
        int part = cleanup.part(new PartData(Names.of("stocked")).toJson());
        cleanup.onCleanup(() -> api.deleteStockOf(part));
        String shelf = Names.of("shelf");
        String bin = Names.of("bin");
        int shelfId = cleanup.location(shelf);
        int binId = cleanup.location(bin);
        api.createStock(part, 3, shelfId);
        api.createStock(part, 4, binId);

        PartPanels panels = new PartPanels(page).open(part, "stock");
        // UI-DET-08: both items are listed with their location
        assertThat(row(shelf)).hasCount(1);
        assertThat(row(bin)).hasCount(1);
        assertThat(row(shelf)).containsText("3");
        assertThat(row(bin)).containsText("4");
        PartDetailPage detail = new PartDetailPage(page).openDetails(part);
        assertThat(detail.detailRow("In Stock")).containsText("7");

        // UI-DET-09: add a third item from the Stock tab
        panels.open(part, "stock");
        panels.clickButton("action-button-add-stock-item");
        page.getByRole(AriaRole.DIALOG).getByLabel("tree-field-location", new Locator.GetByLabelOptions().setExact(true)).click();
        page.getByRole(AriaRole.OPTION, new Page.GetByRoleOptions().setName(shelf)).click();
        panels.dialogField("number-field-quantity").fill("5");
        panels.submitDialog();

        assertThat(panels.dialog()).isHidden();
        assertEquals(3, api.countStock(part));
        assertThat(new PartDetailPage(page).openDetails(part).detailRow("In Stock")).containsText("12");
    }

    @Test
    @Case({"UI-DET-13", "UI-DET-14"})
    @Tag("P1")
    void flowB_assemblyAndBillOfMaterials() {
        String componentName = Names.of("component");
        cleanup.part(new PartData(componentName).toJson());
        int assembly = cleanup.part(new PartData(Names.of("assembly")).assembly(true).toJson());
        PartPanels panels = new PartPanels(page).open(assembly, "bom");

        // UI-DET-13: add a line with a component and a quantity
        panels.clickButton("action-button-edit-bom");
        panels.chooseFirstItem("action-menu-add-bom-items");
        panels.pick("related-field-sub_part", componentName);
        panels.dialogField("text-field-raw_amount").fill("3");
        panels.submitDialog();
        assertThat(panels.dialog()).isHidden();
        assertThat(row(componentName)).hasCount(1);
        assertThat(row(componentName)).containsText("3");

        // UI-DET-14: edit the quantity, then delete the line
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("row-action-menu-0")).first().click();
        page.getByRole(AriaRole.MENUITEM, new Page.GetByRoleOptions().setName("Edit").setExact(true)).click();
        panels.dialogField("text-field-raw_amount").fill("7");
        panels.submitDialog();
        assertThat(panels.dialog()).isHidden();
        assertThat(row(componentName)).containsText("7");

        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("row-action-menu-0")).first().click();
        page.getByRole(AriaRole.MENUITEM, new Page.GetByRoleOptions().setName("Delete").setExact(true)).click();
        dialogButton("Delete").click();
        assertThat(row(componentName)).hasCount(0);
    }

    @Test
    @Case({"UI-ATT-20", "UI-ATT-21", "UI-NEG-07"})
    @Tag("P1")
    void flowC_inactivePartIsKeptButCannotBeChosen() {
        int category = cleanup.category(Names.of("flowc"), null);
        String name = Names.of("retire");
        int part = cleanup.part(new PartData(name).category(category).purchaseable(true).toJson());
        String activeName = Names.of("current");
        int active = cleanup.part(new PartData(activeName).category(category).purchaseable(true).toJson());
        int assembly = cleanup.part(new PartData(Names.of("asm")).assembly(true).toJson());
        int company = api.createSupplier(Names.of("supplier"));
        cleanup.onCleanup(() -> api.delete("/api/company/" + company + "/", null));
        String skuInactive = Names.of("sku-old");
        String skuActive = Names.of("sku-new");
        int spInactive = api.createSupplierPart(part, company, skuInactive);
        cleanup.onCleanup(() -> api.delete("/api/company/part/" + spInactive + "/", null));
        int spActive = api.createSupplierPart(active, company, skuActive);
        cleanup.onCleanup(() -> api.delete("/api/company/part/" + spActive + "/", null));
        int order = api.createPurchaseOrder(company, "UI test order");
        cleanup.onCleanup(() -> api.delete("/api/order/po/" + order + "/", null));

        // UI-ATT-20: make the part inactive, then find it with the inactive filter
        new PartDetailPage(page).openDetails(part);
        PartFormDialog form = new PartPanels(page).openEditForm();
        form.switchOff("active");
        form.submit();
        assertThat(form.dialog()).isHidden();
        assertThat(new PartDetailPage(page).openDetails(part).detailRow("Active")).containsText(NO);
        PartsListPage list = new PartsListPage(page).openCategory(category);
        list.filters.open().clearAll();
        list.filters.close();
        list.filters.open().addChoice("Active", "active", "No");
        list.filters.close();
        assertThat(list.table.rows(name)).hasCount(1);
        assertEquals(false, api.getObject("/api/part/" + part + "/", Map.of()).get("active").getAsBoolean());

        // UI-ATT-21: the bill of materials picker offers the active part but not the inactive one
        PartPanels panels = new PartPanels(page).open(assembly, "bom");
        panels.clickButton("action-button-edit-bom");
        panels.chooseFirstItem("action-menu-add-bom-items");
        var picker = panels.dialogField("related-field-sub_part");
        picker.click();
        picker.fill(activeName);
        assertThat(page.getByRole(AriaRole.OPTION).filter(new Locator.FilterOptions().setHasText(activeName))).hasCount(1);
        picker.fill(name);
        assertThat(page.locator("[id^=react-select][id$=listbox]").getByText("No results found")).isVisible();
        dialogButton("Cancel").click();

        // UI-NEG-07: the purchase order line picker offers the active supplier part but not the inactive one
        page.navigate("/web/purchasing/purchase-order/" + order + "/line-items");
        panels.chooseFirstItem("action-menu-add-line-item");
        var linePicker = panels.dialogField("related-field-part");
        linePicker.click();
        linePicker.fill(skuActive);
        assertThat(page.getByRole(AriaRole.OPTION).filter(new Locator.FilterOptions().setHasText(skuActive))).hasCount(1);
        linePicker.fill(skuInactive);
        assertThat(page.locator("[id^=react-select][id$=listbox]").getByText("No results found")).isVisible();
        dialogButton("Cancel").click();
    }
}
