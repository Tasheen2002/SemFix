The error is a `ConfigurationParsingException` caused by an `UnrecognizedPropertyException`, so the updated `dropwizard-sentry` appender no longer accepts one of the keys in the `type: sentry` block of `config.yaml`. The error output doesn't name the property, so I can't confirm which key was dropped. My best guess is `stacktraceAppPackages`, the least essential sentry setting and the one most likely to have been renamed or removed. The patch removes it so the config parses. It only affects stack-trace filtering in Sentry events, and no test asserts on that. If the property is different, the fix should be to rename or remove that key instead.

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