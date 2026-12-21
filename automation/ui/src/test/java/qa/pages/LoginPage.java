package qa.pages;

import com.microsoft.playwright.Page;
import com.microsoft.playwright.options.AriaRole;

/** The InvenTree login page. The two boxes have no test id; their aria-labels are login-username and login-password. */
public final class LoginPage {

    private final Page page;

    public LoginPage(Page page) {
        this.page = page;
    }

    public void signIn(String baseUrl, String user, String password) {
        page.navigate(baseUrl + "/web/login");
        page.getByLabel("login-username", new Page.GetByLabelOptions().setExact(true)).fill(user);
        page.getByLabel("login-password", new Page.GetByLabelOptions().setExact(true)).fill(password);
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("Log In").setExact(true)).click();
        try {
            // COMMIT: do not also wait for the page "load" event; the single-page app can be slow to finish loading.
            page.waitForURL(url -> !url.contains("/login"), new Page.WaitForURLOptions()
                    .setWaitUntil(com.microsoft.playwright.options.WaitUntilState.COMMIT).setTimeout(45_000));
        } catch (RuntimeException e) {
            throw new IllegalStateException("Sign-in did not leave the login page for user '" + user + "'. Check the credentials in .env.", e);
        }
    }
}
