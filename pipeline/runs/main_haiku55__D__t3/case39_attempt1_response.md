The new `dropwizard-sentry` build no longer recognizes the `stacktraceAppPackages` key in the Sentry appender config. Dropwizard fails on unknown properties, so config parsing fails before any test runs. I could not inspect the library's appender factory, so I'm inferring the property change from the error. The fix removes that key, which only affects stack-trace grouping in Sentry and no test asserts on it. If you want to keep that behavior, the key should be renamed to whatever the new version expects.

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