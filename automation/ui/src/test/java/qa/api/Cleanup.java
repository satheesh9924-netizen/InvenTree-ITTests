package qa.api;

import com.google.gson.JsonObject;
import java.util.ArrayDeque;
import java.util.Deque;

/**
 * Removes what a test created, newest first. Parts must be inactive before they can be deleted,
 * and a category is deleted without touching parts or child categories (those are removed on their own).
 * Locations and settings are handled the same way. A failure here is printed but does not fail the test.
 */
public final class Cleanup {

    private enum Kind { PART, CATEGORY, LOCATION, TEMPLATE, ACTION }

    private record Item(Kind kind, int id, Runnable action) {
    }

    private final ApiClient api;
    private final Deque<Item> items = new ArrayDeque<>();

    public Cleanup(ApiClient api) {
        this.api = api;
    }

    public int category(String name, Integer parentId) {
        int id = api.createCategory(name, parentId);
        items.push(new Item(Kind.CATEGORY, id, null));
        return id;
    }

    public int location(String name) {
        int id = api.createLocation(name);
        items.push(new Item(Kind.LOCATION, id, null));
        return id;
    }

    /** Parameter template; deleting it also removes the parameters that use it. */
    public int parameterTemplate(String name, String units) {
        int id = api.createParameterTemplate(name, units);
        items.push(new Item(Kind.TEMPLATE, id, null));
        return id;
    }

    /** Registers a category that the UI created, so it is removed after the test. */
    public void trackCategory(int id) {
        items.push(new Item(Kind.CATEGORY, id, null));
    }

    /** Registers a part that the UI created, so it is removed after the test. */
    public void trackPart(int id) {
        items.push(new Item(Kind.PART, id, null));
    }

    /** Registers any other undo step (for example restoring a setting). Runs in newest-first order with the rest. */
    public void onCleanup(Runnable action) {
        items.push(new Item(Kind.ACTION, 0, action));
    }

    public int part(JsonObject body) {
        int id = api.createPart(body);
        items.push(new Item(Kind.PART, id, null));
        return id;
    }

    public void run() {
        while (!items.isEmpty()) {
            Item item = items.pop();
            try {
                if (item.kind() == Kind.ACTION) {
                    item.action().run();
                } else if (item.kind() == Kind.TEMPLATE) {
                    api.delete("/api/parameter/template/" + item.id() + "/", null);
                } else if (item.kind() == Kind.LOCATION) {
                    api.delete("/api/stock/location/" + item.id() + "/", null);
                } else if (item.kind() == Kind.PART) {
                    JsonObject off = new JsonObject();
                    off.addProperty("active", false);
                    api.patch("/api/part/" + item.id() + "/", off);
                    api.delete("/api/part/" + item.id() + "/", null);
                } else {
                    JsonObject body = new JsonObject();
                    body.addProperty("delete_parts", false);
                    body.addProperty("delete_child_categories", false);
                    api.delete("/api/part/category/" + item.id() + "/", body);
                }
            } catch (RuntimeException e) {
                System.err.println("Cleanup warning for " + item + ": " + e.getMessage());
            }
        }
    }
}
