The failure is a config-parsing error: `UnrecognizedPropertyException` means the `sentry` appender in `config.yaml` sets a property the updated `dhatim:dropwizard-sentry` no longer accepts. I can't see the new appender factory from the repo, and the exception text isn't in the log excerpt, so I can't confirm which property it is. My best guess is `stacktraceAppPackages`. Removing it lets the config parse again. The cost is that stack traces will no longer be marked as in-app for `uk.gov.pay`. If the build log names a different property, that is the line to change instead.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -27,4 +27,3 @@
       threshold: ERROR
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
```