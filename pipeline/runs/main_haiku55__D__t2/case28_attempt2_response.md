The new `dropwizard-sentry` version no longer recognizes the `stacktraceAppPackages` key in the Sentry appender config. Dropwizard's strict config parsing then fails with `UnrecognizedPropertyException` before the app starts. The fix removes that unrecognized key from `config.yaml`. The dependency stays at `2.0.28-8`, and no test changes. This is inferred from the error, since I could not inspect the new library's appender class, so the removal is the likely fix rather than a verified one.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -27,5 +27,4 @@
       threshold: ERROR
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
 worldpayDataLocation: ${WORLDPAY_DATA_LOCATION:-file:///app/data/worldpay/GENERIC2ISOCPTISSUERPREPAID.CSV}
```