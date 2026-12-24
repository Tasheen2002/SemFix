The dhatim `dropwizard-sentry` 2.0.26-3 release no longer accepts the `stacktraceAppPackages` property on the sentry appender, so Dropwizard's config parsing fails with `UnrecognizedPropertyException` when it loads `config.yaml`. I can't confirm the exact removed or renamed field from the logs alone, so this fix assumes it is `stacktraceAppPackages`. The change drops that line from the sentry appender. The dependency stays at 2.0.26-3, and the sentry stacktrace grouping setting is the only thing affected. The integration tests don't exercise Sentry.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -27,5 +27,4 @@
       threshold: ERROR
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
```