package qa.tests;

import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;

import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.Map;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import qa.core.Case;
import qa.core.UiTest;
import qa.data.Names;
import qa.data.PartData;
import qa.pages.CategoryFormDialog;
import qa.pages.CategoryPage;
import qa.pages.PartsListPage;

class CategoryTests extends UiTest {

    @Test
    @Case("UI-CAT-07")
    @Tag("P1")
    void filtersNarrowTheCategoryPartsListAndClearRestoresIt() {
        int category = cleanup.category(Names.of("filters"), null);
        // Three parts that differ in two attributes: both, only assembly, only purchaseable.
        cleanup.part(new PartData(Names.of("both")).category(category).assembly(true).purchaseable(true).toJson());
        cleanup.part(new PartData(Names.of("assy")).category(category).assembly(true).purchaseable(false).toJson());
        cleanup.part(new PartData(Names.of("buy")).category(category).assembly(false).purchaseable(true).toJson());

        PartsListPage list = new PartsListPage(page).openCategory(category);
        assertThat(list.table.rows(Names.prefix())).hasCount(3);

        list.filters.open().addChoice("Assembly", "assembly", "Yes");
        list.filters.close();
        assertThat(list.table.rows(Names.prefix())).hasCount(2);

        list.filters.open().addChoice("Purchaseable", "purchaseable", "Yes");
        list.filters.close();
        assertThat(list.table.rows(Names.prefix())).hasCount(1);

        list.filters.open().clearAll();
        list.filters.close();
        assertThat(list.table.rows(Names.prefix())).hasCount(3);
    }

    @Test
    @Case("UI-CAT-08")
    @Tag("P2")
    void searchInsideACategoryKeepsOnlyMatchingParts() {
        int category = cleanup.category(Names.of("search"), null);
        cleanup.part(new PartData(Names.of("bolt-m3")).category(category).toJson());
        cleanup.part(new PartData(Names.of("bolt-m4")).category(category).toJson());
        cleanup.part(new PartData(Names.of("washer")).category(category).toJson());

        PartsListPage list = new PartsListPage(page).openCategory(category);
        assertThat(list.table.rows(Names.prefix())).hasCount(3);

        list.table.searchFor("bolt");
        assertThat(list.table.rows("bolt-m")).hasCount(2);
        assertThat(list.table.rows("washer")).hasCount(0);
    }

    @Test
    @Case("UI-CAT-01")
    @Tag("P1")
    void createTopLevelCategory() {
        String name = Names.of("top");
        CategoryPage categories = new CategoryPage(page).openTopLevel();

        categories.openAddCategoryForm().name(name).submit();

        int id = categories.newCategoryIdFromUrl(-1);
        cleanup.trackCategory(id);
        // Parts > <new category>: it sits directly under the top level
        assertThat(categories.breadcrumbLinks()).hasCount(2);
        categories.openTopLevel();
        assertThat(categories.table.rows(name)).hasCount(1);
    }

    @Test
    @Case("UI-CAT-02")
    @Tag("P1")
    void createSubcategoryUnderAParent() {
        int parent = cleanup.category(Names.of("parent"), null);
        String name = Names.of("child");
        CategoryPage categories = new CategoryPage(page).openSubcategories(parent);

        categories.openAddCategoryForm().name(name).submit();

        int child = categories.newCategoryIdFromUrl(parent);
        cleanup.trackCategory(child);
        // Parts > parent > child
        assertThat(categories.breadcrumbLinks()).hasCount(3);
        categories.openSubcategories(parent);
        assertThat(categories.table.rows(name)).hasCount(1);
    }

    @Test
    @Case("UI-CAT-04")
    @Tag("P1")
    void categoryListsPartsOfItsSubcategories() {
        int a = cleanup.category(Names.of("a"), null);
        int b = cleanup.category(Names.of("b"), a);
        String inA = Names.of("in-a");
        String inB = Names.of("in-b");
        cleanup.part(new PartData(inA).category(a).toJson());
        cleanup.part(new PartData(inB).category(b).toJson());

        PartsListPage list = new PartsListPage(page).openCategory(a);

        assertThat(list.table.rows(inA)).hasCount(1);
        assertThat(list.table.rows(inB)).hasCount(1);
    }

    @Test
    @Case("UI-CAT-11")
    @Tag("P1")
    void categoryCannotBecomeAChildOfItsOwnDescendant() {
        String aName = Names.of("outer");
        String bName = Names.of("inner");
        int a = cleanup.category(aName, null);
        cleanup.category(bName, a);

        CategoryPage page1 = new CategoryPage(page).openSubcategories(a);
        CategoryFormDialog form = page1.openEditForm();
        form.parent(bName).submit();

        assertThat(form.dialog()).isVisible();
        assertThat(form.dialog()).containsText("Invalid choice");
        var stored = api.getObject("/api/part/category/" + a + "/", Map.of());
        assertTrue(stored.get("parent").isJsonNull(), "the category must still be at the top level");
    }

    @Test
    @Case("UI-CAT-16")
    @Tag("P1")
    void parametricViewShowsTheParametersOfAllPartsInTheCategory() {
        int category = cleanup.category(Names.of("param"), null);
        String template = Names.of("tpl");
        int templateId = cleanup.parameterTemplate(template, "mm");
        String first = Names.of("p1");
        String second = Names.of("p2");
        int p1 = cleanup.part(new PartData(first).category(category).toJson());
        int p2 = cleanup.part(new PartData(second).category(category).toJson());
        api.createPartParameter(templateId, p1, "312");
        api.createPartParameter(templateId, p2, "458");

        PartsListPage list = new PartsListPage(page).openCategory(category).showParametricView();

        assertThat(list.panelText(template)).isVisible();
        assertThat(list.table.rows(first)).containsText("312");
        assertThat(list.table.rows(second)).containsText("458");
    }
}
