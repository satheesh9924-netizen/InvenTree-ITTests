package qa.core;

import com.microsoft.playwright.BrowserContext;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.EnumMap;
import java.util.Map;
import qa.config.Settings;
import qa.pages.LoginPage;

/**
 * Signs in once per user per run through the real login page and saves the browser session.
 * Later tests start from that saved session instead of logging in again.
 */
final class AuthState {

    private static final Map<Role, Path> READY = new EnumMap<>(Role.class);

    private AuthState() {
    }

    static synchronized Path stateFor(Role role) {
        Path existing = READY.get(role);
        if (existing != null) {
            return existing;
        }
        Settings s = Settings.get();
        String user = role == Role.ADMIN ? s.adminUser : s.viewerUser;
        String pass = role == Role.ADMIN ? s.adminPassword : s.viewerPassword;
        if (user.isEmpty() || pass.isEmpty()) {
            throw new IllegalStateException("No credentials configured for role " + role + " (see .env.example).");
        }
        Path file = Paths.get("target", "auth", role.fileName + ".json");
        try {
            Files.createDirectories(file.getParent());
        } catch (IOException e) {
            throw new IllegalStateException(e);
        }
        BrowserContext ctx = Browsers.browser().newContext();
        try {
            new LoginPage(ctx.newPage()).signIn(s.baseUrl, user, pass);
            ctx.storageState(new BrowserContext.StorageStateOptions().setPath(file));
        } finally {
            ctx.close();
        }
        READY.put(role, file);
        return file;
    }
}
