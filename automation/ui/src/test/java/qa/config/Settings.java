package qa.config;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Settings shared with the API suite. Values come from the root .env file (or the file named in ENV_FILE)
 * and then from real environment variables, which win. Nothing is hard-coded and no secret is stored here.
 */
public final class Settings {

    private static Settings instance;

    public final String target;
    public final String baseUrl;
    public final String adminUser;
    public final String adminPassword;
    public final String viewerUser;
    public final String viewerPassword;
    public final boolean headed;
    public final int slowMoMs;

    private Settings(Map<String, String> v) {
        this.target = v.getOrDefault("INVENTREE_TARGET", "local").trim().toLowerCase();
        this.baseUrl = v.getOrDefault("INVENTREE_URL", "http://localhost").trim().replaceAll("/+$", "");
        this.adminUser = v.getOrDefault("INVENTREE_USERNAME", "").trim();
        this.adminPassword = v.getOrDefault("INVENTREE_PASSWORD", "");
        this.viewerUser = v.getOrDefault("INVENTREE_VIEWER_USERNAME", "").trim();
        this.viewerPassword = v.getOrDefault("INVENTREE_VIEWER_PASSWORD", "");
        this.headed = Boolean.parseBoolean(v.getOrDefault("UI_HEADED", "false"));
        this.slowMoMs = Integer.parseInt(v.getOrDefault("UI_SLOWMO_MS", "0").trim());

        // Same safety rule as the API suite: the public demo is only used when the target says so.
        if (!isDemo() && baseUrl.contains("demo.inventree.org")) {
            throw new IllegalStateException("INVENTREE_URL points at the public demo but INVENTREE_TARGET is not 'demo'. Refusing to run.");
        }
        if (adminUser.isEmpty() || adminPassword.isEmpty()) {
            throw new IllegalStateException("INVENTREE_USERNAME and INVENTREE_PASSWORD must be set (see .env.example).");
        }
    }

    public boolean isDemo() {
        return "demo".equals(target);
    }

    public boolean hasViewer() {
        return !viewerUser.isEmpty() && !viewerPassword.isEmpty();
    }

    public static synchronized Settings get() {
        if (instance == null) {
            instance = load();
        }
        return instance;
    }

    private static Settings load() {
        Map<String, String> values = new HashMap<>();
        Path file = findEnvFile();
        if (file != null) {
            values.putAll(parse(file));
        }
        for (Map.Entry<String, String> e : System.getenv().entrySet()) {
            if (e.getKey().startsWith("INVENTREE_") || e.getKey().startsWith("UI_")) {
                values.put(e.getKey(), e.getValue());
            }
        }
        return new Settings(values);
    }

    private static Path findEnvFile() {
        String named = System.getenv("ENV_FILE");
        if (named != null && !named.isBlank()) {
            Path p = Paths.get(named);
            return Files.isRegularFile(p) ? p : null;
        }
        Path dir = Paths.get("").toAbsolutePath();
        for (int i = 0; i < 4 && dir != null; i++, dir = dir.getParent()) {
            Path candidate = dir.resolve(".env");
            if (Files.isRegularFile(candidate)) {
                return candidate;
            }
        }
        return null;
    }

    /** Minimal KEY=VALUE reader: skips blank lines and comments, strips one pair of quotes. */
    private static Map<String, String> parse(Path file) {
        Map<String, String> out = new HashMap<>();
        try {
            List<String> lines = Files.readAllLines(file);
            for (String raw : lines) {
                String line = raw.strip();
                if (line.isEmpty() || line.startsWith("#") || !line.contains("=")) {
                    continue;
                }
                if (line.startsWith("export ")) {
                    line = line.substring(7).strip();
                }
                int i = line.indexOf('=');
                String key = line.substring(0, i).strip();
                String val = line.substring(i + 1).strip();
                if (val.length() >= 2 && (val.startsWith("\"") && val.endsWith("\"") || val.startsWith("'") && val.endsWith("'"))) {
                    val = val.substring(1, val.length() - 1);
                }
                out.put(key, val);
            }
        } catch (IOException e) {
            throw new IllegalStateException("Cannot read " + file, e);
        }
        return out;
    }
}
