The failure is a config-parsing error in the Sentry appender block. The newer `dropwizard-sentry` build no longer accepts the `stacktraceAppPackages` property that `config.yaml` sets, so Jackson rejects it as unrecognized. I can't inspect the library source here, so this is inferred from the error rather than confirmed. The fix removes that property from the Sentry appender config. The other Sentry settings (`threshold`, `dsn`, `environment`) stay unchanged, and the dependency stays at `2.0.28-8`.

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