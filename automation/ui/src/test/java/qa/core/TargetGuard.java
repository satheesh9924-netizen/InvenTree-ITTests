package qa.core;

import org.junit.jupiter.api.extension.ConditionEvaluationResult;
import org.junit.jupiter.api.extension.ExecutionCondition;
import org.junit.jupiter.api.extension.ExtensionContext;
import qa.config.Settings;

/** On the public demo only tests tagged "readonly" run; everything else is skipped. Same rule as the API suite. */
public final class TargetGuard implements ExecutionCondition {

    @Override
    public ConditionEvaluationResult evaluateExecutionCondition(ExtensionContext ctx) {
        if (!Settings.get().isDemo()) {
            return ConditionEvaluationResult.enabled("target is local");
        }
        if (ctx.getTestMethod().isEmpty()) {
            return ConditionEvaluationResult.enabled("class level; methods are checked one by one");
        }
        return ctx.getTags().contains("readonly")
                ? ConditionEvaluationResult.enabled("readonly test on the demo")
                : ConditionEvaluationResult.disabled("demo target: only tests tagged readonly run");
    }
}
