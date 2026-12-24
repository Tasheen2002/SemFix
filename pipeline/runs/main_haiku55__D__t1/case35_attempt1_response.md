The updated `dhatim:dropwizard-sentry` appender no longer accepts the `stacktraceAppPackages` key in `logging.appenders[sentry]`, so Dropwizard's config parser rejects `config.yaml` with an `UnrecognizedPropertyException`. The full error message would name the exact key, which isn't in the log excerpt. I'm removing that key as the most likely culprit, since it is the sentry-specific setting. If the error names a different key, that key should be removed or renamed instead.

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