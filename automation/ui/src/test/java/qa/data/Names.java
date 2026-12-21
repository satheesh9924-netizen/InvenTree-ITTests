package qa.data;

import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Unique names for test data: "QA" + 8 hex characters + "U" (U for UI) + label + counter.
 * The shape matches the pattern in scripts/cleanup_leftovers.py, so leftovers from an aborted run can be removed.
 */
public final class Names {

    private static final String PREFIX = "QA" + UUID.randomUUID().toString().replace("-", "").substring(0, 8) + "U";
    private static final AtomicInteger COUNTER = new AtomicInteger();

    private Names() {
    }

    public static String prefix() {
        return PREFIX;
    }

    public static String of(String label) {
        return PREFIX + "-" + label + "-" + COUNTER.incrementAndGet();
    }
}
