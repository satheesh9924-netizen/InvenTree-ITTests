package qa.core;

import com.microsoft.playwright.Page;
import com.microsoft.playwright.Tracing;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import org.junit.jupiter.api.extension.AfterTestExecutionCallback;
import org.junit.jupiter.api.extension.ExtensionContext;

/** Saves a screenshot and a Playwright trace for a failed test only. Passed tests leave no artefacts. */
public final class QaExtension implements AfterTestExecutionCallback {

    @Override
    public void afterTestExecution(ExtensionContext ctx) throws IOException {
        Object instance = ctx.getRequiredTestInstance();
        if (!(instance instanceof UiTest test) || test.page == null || test.context == null) {
            return;
        }
        if (ctx.getExecutionException().isPresent()) {
            String name = ctx.getRequiredTestClass().getSimpleName() + "." + ctx.getRequiredTestMethod().getName();
            Path dir = Paths.get("target", "artifacts", name.replaceAll("[^A-Za-z0-9._-]", "_"));
            Files.createDirectories(dir);
            try {
                test.page.screenshot(new Page.ScreenshotOptions().setPath(dir.resolve("failure.png")).setFullPage(true));
            } catch (RuntimeException ignored) {
                // page may already be closed
            }
            test.context.tracing().stop(new Tracing.StopOptions().setPath(dir.resolve("trace.zip")));
        } else {
            test.context.tracing().stop();
        }
    }
}
