package qa.api;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import com.microsoft.playwright.APIRequest;
import com.microsoft.playwright.APIRequestContext;
import com.microsoft.playwright.APIResponse;
import com.microsoft.playwright.Playwright;
import com.microsoft.playwright.options.RequestOptions;
import java.nio.charset.StandardCharsets;
import java.util.Base64;
import java.util.Map;
import com.google.gson.JsonElement;

/**
 * Creates and removes test data through the InvenTree REST API (not through the UI under test).
 * The user name and password are exchanged once for an API token, as in the API suite.
 */
public final class ApiClient implements AutoCloseable {

    private static final Gson GSON = new Gson();

    private final APIRequestContext ctx;

    public ApiClient(Playwright playwright, String baseUrl, String user, String password) {
        String basic = Base64.getEncoder().encodeToString((user + ":" + password).getBytes(StandardCharsets.UTF_8));
        APIRequestContext boot = playwright.request().newContext(new APIRequest.NewContextOptions()
                .setBaseURL(baseUrl)
                .setExtraHTTPHeaders(Map.of("Authorization", "Basic " + basic)));
        String token;
        try {
            APIResponse r = boot.get("/api/user/me/token/", RequestOptions.create().setQueryParam("name", "ui-suite"));
            if (!r.ok()) {
                throw new IllegalStateException("Token request failed: HTTP " + r.status() + " (check INVENTREE_USERNAME / INVENTREE_PASSWORD)");
            }
            token = GSON.fromJson(r.text(), JsonObject.class).get("token").getAsString();
        } finally {
            boot.dispose();
        }
        this.ctx = playwright.request().newContext(new APIRequest.NewContextOptions()
                .setBaseURL(baseUrl)
                .setExtraHTTPHeaders(Map.of("Authorization", "Token " + token, "Accept", "application/json")));
    }

    public JsonObject post(String path, JsonObject body) {
        return check("POST", path, ctx.post(path, json(body)));
    }

    public JsonObject patch(String path, JsonObject body) {
        return check("PATCH", path, ctx.patch(path, json(body)));
    }

    /** Returns the HTTP status; the caller decides whether a failure matters. */
    public int delete(String path, JsonObject bodyOrNull) {
        RequestOptions options = bodyOrNull == null ? RequestOptions.create() : json(bodyOrNull);
        return ctx.delete(path, options).status();
    }

    public JsonObject getObject(String path, Map<String, String> query) {
        RequestOptions options = RequestOptions.create();
        for (Map.Entry<String, String> e : query.entrySet()) {
            options.setQueryParam(e.getKey(), e.getValue());
        }
        return check("GET", path, ctx.get(path, options));
    }

    /** Number of parts matching the query (uses the paged form of the list, which needs a limit). */
    public int countParts(Map<String, String> filters) {
        Map<String, String> query = new java.util.HashMap<>(filters);
        query.put("limit", "1");
        return getObject("/api/part/", query).get("count").getAsInt();
    }

    public String globalSetting(String key) {
        JsonElement v = getObject("/api/settings/global/" + key + "/", Map.of()).get("value");
        return v.getAsString();
    }

    public void setGlobalSetting(String key, String value) {
        JsonObject body = new JsonObject();
        body.addProperty("value", value);
        patch("/api/settings/global/" + key + "/", body);
    }

    public int createParameterTemplate(String name, String units) {
        JsonObject body = new JsonObject();
        body.addProperty("name", name);
        body.addProperty("description", "UI test parameter");
        body.addProperty("units", units);
        return post("/api/parameter/template/", body).get("pk").getAsInt();
    }

    /** Sets a parameter value on a part (generic parameter endpoint of InvenTree 1.7.x). */
    public void createPartParameter(int templateId, int partId, String value) {
        JsonObject body = new JsonObject();
        body.addProperty("template", templateId);
        body.addProperty("model_type", "part");
        body.addProperty("model_id", partId);
        body.addProperty("data", value);
        post("/api/parameter/", body);
    }

    public int createLocation(String name) {
        JsonObject body = new JsonObject();
        body.addProperty("name", name);
        body.addProperty("description", "UI test location");
        return post("/api/stock/location/", body).get("pk").getAsInt();
    }

    public int createCategory(String name, Integer parentId) {
        JsonObject body = new JsonObject();
        body.addProperty("name", name);
        body.addProperty("description", "UI test category");
        if (parentId != null) {
            body.addProperty("parent", parentId);
        }
        return post("/api/part/category/", body).get("pk").getAsInt();
    }

    /** HTTP status of a GET, for checking that something no longer exists. */
    public int getStatus(String path) {
        return ctx.get(path).status();
    }

    /** HTTP status of a POST; used when the test expects the server to refuse. */
    public int postStatus(String path, JsonObject body) {
        return ctx.post(path, json(body)).status();
    }

    /** Id of the first part whose name matches the search text. */
    public int partIdByName(String name) {
        JsonObject page = getObject("/api/part/", Map.of("search", name, "limit", "5"));
        return page.getAsJsonArray("results").get(0).getAsJsonObject().get("pk").getAsInt();
    }

    /** Id of the part with this name and revision, or -1 when there is none. */
    public int partIdByNameAndRevision(String name, String revision) {
        JsonObject page = getObject("/api/part/", Map.of("search", name, "limit", "20"));
        for (var e : page.getAsJsonArray("results")) {
            JsonObject p = e.getAsJsonObject();
            if (p.get("name").getAsString().equals(name) && p.get("revision").getAsString().equals(revision)) {
                return p.get("pk").getAsInt();
            }
        }
        return -1;
    }

    /** Creates a stock item and returns its id. */
    public int createStock(int partId, int quantity) {
        JsonObject body = new JsonObject();
        body.addProperty("part", partId);
        body.addProperty("quantity", quantity);
        return stockId(body);
    }

    /** The stock create call answers with a list of the created items, not a single object. */
    private int stockId(JsonObject body) {
        APIResponse r = ctx.post("/api/stock/", json(body));
        if (!r.ok()) {
            throw new IllegalStateException("POST /api/stock/ failed: HTTP " + r.status() + " " + r.text());
        }
        JsonElement e = GSON.fromJson(r.text(), JsonElement.class);
        JsonObject item = e.isJsonArray() ? e.getAsJsonArray().get(0).getAsJsonObject() : e.getAsJsonObject();
        return item.get("pk").getAsInt();
    }

    /** Creates a stock item at a location and returns its id. */
    public int createStock(int partId, int quantity, int locationId) {
        JsonObject body = new JsonObject();
        body.addProperty("part", partId);
        body.addProperty("quantity", quantity);
        body.addProperty("location", locationId);
        return stockId(body);
    }

    /** Deletes every stock item of a part (the part cannot be removed while it has stock). */
    public void deleteStockOf(int partId) {
        JsonObject page = getObject("/api/stock/", Map.of("part", String.valueOf(partId), "limit", "100"));
        for (var e : page.getAsJsonArray("results")) {
            delete("/api/stock/" + e.getAsJsonObject().get("pk").getAsInt() + "/", null);
        }
    }

    /** Creates a supplier company and returns its id. */
    public int createSupplier(String name) {
        JsonObject body = new JsonObject();
        body.addProperty("name", name);
        body.addProperty("is_supplier", true);
        return post("/api/company/", body).get("pk").getAsInt();
    }

    public int createSupplierPart(int partId, int supplierId, String sku) {
        JsonObject body = new JsonObject();
        body.addProperty("part", partId);
        body.addProperty("supplier", supplierId);
        body.addProperty("SKU", sku);
        return post("/api/company/part/", body).get("pk").getAsInt();
    }

    public int createPurchaseOrder(int supplierId, String description) {
        JsonObject body = new JsonObject();
        body.addProperty("supplier", supplierId);
        body.addProperty("description", description);
        return post("/api/order/po/", body).get("pk").getAsInt();
    }

    /** Number of stock items of a part. */
    public int countStock(int partId) {
        return getObject("/api/stock/", Map.of("part", String.valueOf(partId), "limit", "1")).get("count").getAsInt();
    }

    public int createPart(JsonObject body) {
        return post("/api/part/", body).get("pk").getAsInt();
    }

    private static RequestOptions json(JsonObject body) {
        return RequestOptions.create().setHeader("Content-Type", "application/json").setData(GSON.toJson(body));
    }

    private static JsonObject check(String method, String path, APIResponse r) {
        if (!r.ok()) {
            throw new IllegalStateException(method + " " + path + " failed: HTTP " + r.status() + " " + r.text());
        }
        return GSON.fromJson(r.text(), JsonObject.class);
    }

    @Override
    public void close() {
        ctx.dispose();
    }
}
