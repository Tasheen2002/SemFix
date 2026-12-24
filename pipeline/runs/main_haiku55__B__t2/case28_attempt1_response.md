The new `dropwizard-sentry` version no longer accepts the `stacktraceAppPackages` key under the sentry appender in `config.yaml`, so Dropwizard fails to parse the configuration before any test runs. I can't see the library's new property name from the files provided, so this patch removes the unrecognized key. That only affects stacktrace-package filtering for Sentry reports, not the tested endpoints. If you want to keep that behavior, look up the renamed property in the 2.0.28-8 release and use that name instead.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -28,4 +28,3 @@
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
```