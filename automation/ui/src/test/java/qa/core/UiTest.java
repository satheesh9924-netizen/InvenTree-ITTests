package qa.core;

import com.microsoft.playwright.BrowserContext;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.Tracing;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.extension.ExtendWith;
import qa.api.ApiClient;
import qa.api.Cleanup;
import qa.config.Settings;

/**
 * Base class for UI tests. Each test gets a fresh browser context that is already signed in,
 * an API client for creating its own data, and a cleanup list that is emptied after the test.
 */
@ExtendWith({TargetGuard.class, QaExtension.class})
public abstract class UiTest {

    protected final Settings cfg = Settings.get();
    protected BrowserContext context;
    protected Page page;
    protected ApiClient api;
    protected Cleanup cleanup;

    /** Override to run a test as another user. */
    protected Role role() {
        return Role.ADMIN;
    }

    @BeforeEach
    void openBrowser() {
        api = Browsers.adminApi();
        cleanup = new Cleanup(api);
        context = Browsers.newContext(role());
        context.tracing().start(new Tracing.StartOptions().setScreenshots(true).setSnapshots(true));
        page = context.newPage();
    }

    @AfterEach
    void closeBrowser() {
        try {
            if (context != null) {
                context.close();
            }
        } finally {
            if (cleanup != null) {
                cleanup.run();
            }
        }
    }
}
