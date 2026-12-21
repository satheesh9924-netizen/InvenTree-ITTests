package qa.tests;

import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;
import static org.junit.jupiter.api.Assertions.assertFalse;

import com.microsoft.playwright.Locator;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.options.AriaRole;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import qa.core.Case;
import qa.core.Role;
import qa.core.UiTest;
import qa.data.Names;
import qa.data.PartData;
import qa.pages.PartDetailPage;

/** Runs as the view-only user qa_viewer (not on the demo). */
class PartPermissionTests extends UiTest {

    @Override
    protected Role role() {
        return Role.VIEWER;
    }

    /** True when the menu exists and offers the item as an enabled choice. */
    private boolean offered(String menu, String itemSuffix) {
        Locator button = page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName(menu).setExact(true)).first();
        if (button.count() == 0 || !button.isEnabled()) {
            return false;
        }
        button.click();
        Locator item = page.getByRole(AriaRole.MENUITEM, new Page.GetByRoleOptions().setName(menu + itemSuffix));
        boolean enabled = item.count() > 0 && item.first().getAttribute("data-disabled") == null;
        page.keyboard().press("Escape");
        return enabled;
    }

    @Test
    @Case("UI-NEG-10")
    @Tag("P1")
    void viewOnlyUserIsOfferedNoChangeActions() {
        int category = cleanup.category(Names.of("viewcat"), null);
        int part = cleanup.part(new PartData(Names.of("viewpart")).category(category).toJson());

        new PartDetailPage(page).openDetails(part);
        assertFalse(offered("action-menu-part-actions", "-edit"), "Edit must not be offered");
        assertFalse(offered("action-menu-part-actions", "-delete"), "Delete must not be offered");
        assertFalse(offered("action-menu-part-actions", "-duplicate"), "Duplicate must not be offered");

        page.navigate("/web/part/category/" + category + "/subcategories");
        assertThat(page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("action-button-add-part-category"))).hasCount(0);
        assertFalse(offered("action-menu-category-actions", "-edit"), "Category edit must not be offered");
        assertFalse(offered("action-menu-category-actions", "-delete"), "Category delete must not be offered");
    }
}
