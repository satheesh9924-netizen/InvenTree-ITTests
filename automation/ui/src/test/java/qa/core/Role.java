package qa.core;

/** Which user a test runs as. */
public enum Role {
    ADMIN("admin"),
    VIEWER("viewer");

    public final String fileName;

    Role(String fileName) {
        this.fileName = fileName;
    }
}
