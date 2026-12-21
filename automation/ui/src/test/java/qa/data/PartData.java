package qa.data;

import com.google.gson.JsonObject;

/** Builds the JSON body for creating a part through the API. */
public final class PartData {

    private final JsonObject json = new JsonObject();

    public PartData(String name) {
        json.addProperty("name", name);
        json.addProperty("description", "UI test part");
    }

    public PartData category(int categoryId) {
        json.addProperty("category", categoryId);
        return this;
    }

    public PartData ipn(String value) {
        json.addProperty("IPN", value);
        return this;
    }

    public PartData revision(String value) {
        json.addProperty("revision", value);
        return this;
    }

    public PartData keywords(String value) {
        json.addProperty("keywords", value);
        return this;
    }

    public PartData link(String value) {
        json.addProperty("link", value);
        return this;
    }

    public PartData units(String value) {
        json.addProperty("units", value);
        return this;
    }

    public PartData assembly(boolean value) {
        json.addProperty("assembly", value);
        return this;
    }

    public PartData purchaseable(boolean value) {
        json.addProperty("purchaseable", value);
        return this;
    }

    public PartData active(boolean value) {
        json.addProperty("active", value);
        return this;
    }

    public PartData locked(boolean value) {
        json.addProperty("locked", value);
        return this;
    }

    public PartData virtual(boolean value) {
        json.addProperty("virtual", value);
        return this;
    }

    public PartData template(boolean value) {
        json.addProperty("is_template", value);
        return this;
    }

    public PartData testable(boolean value) {
        json.addProperty("testable", value);
        return this;
    }

    public PartData revisionOf(int partId) {
        json.addProperty("revision_of", partId);
        return this;
    }

    public JsonObject toJson() {
        return json;
    }
}
