package qa.core;

import com.microsoft.playwright.Browser;
import com.microsoft.playwright.BrowserContext;
import com.microsoft.playwright.BrowserType;
import com.microsoft.playwright.Playwright;
import qa.api.ApiClient;
import qa.config.Settings;

/** One Playwright and one Chromium for the whole run, started on first use and closed at the end. */
public final class Browsers {

    public static final int WIDTH = 1400;
    public static final int HEIGHT = 900;

    private static Playwright playwright;
    private static Browser browser;
    private static ApiClient adminApi;

    static {
        Runtime.getRuntime().addShutdownHook(new Thread(Browsers::close));
    }

    private Browsers() {
    }

    static synchronized Playwright playwright() {
        if (playwright == null) {
            playwright = Playwright.create();
        }
        return playwright;
    }

    static synchronized Browser browser() {
        if (browser == null) {
            Settings s = Settings.get();
            browser = playwright().chromium().launch(
                    new BrowserType.LaunchOptions().setHeadless(!s.headed).setSlowMo(s.slowMoMs));
        }
        return browser;
    }

    /** A new, isolated browser context that starts already signed in as the given role. */
    static BrowserContext newContext(Role role) {
        return browser().newContext(new Browser.NewContextOptions()
                .setBaseURL(Settings.get().baseUrl)
                .setViewportSize(WIDTH, HEIGHT)
                .setStorageStatePath(AuthState.stateFor(role)));
    }

    /** API client for creating and removing test data (admin user, token exchanged once per run). */
    static synchronized ApiClient adminApi() {
        if (adminApi == null) {
            Settings s = Settings.get();
            adminApi = new ApiClient(playwright(), s.baseUrl, s.adminUser, s.adminPassword);
        }
        return adminApi;
    }

    private static synchronized void close() {
        try {
            if (adminApi != null) {
                adminApi.close();
            }
            if (browser != null) {
                browser.close();
            }
            if (playwright != null) {
                playwright.close();
            }
        } catch (RuntimeException ignored) {
            // shutting down; nothing useful to do
        }
    }
}
