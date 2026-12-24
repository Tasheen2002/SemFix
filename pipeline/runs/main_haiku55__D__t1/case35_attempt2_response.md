The `dropwizard-sentry` 2.0.28-3 appender no longer accepts the `stacktraceAppPackages` property in the sentry appender config, so Dropwizard fails to parse `config.yaml` with an `UnrecognizedPropertyException`. The fix removes that property from the sentry appender. Errors and the DSN and environment settings are unchanged. I could not confirm the exact property rename from the files provided, so this is the minimal change that clears the parse failure. Stack-trace in-app package grouping is lost; if it matters, the replacement property name should be checked against the 2.0.28-3 docs.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -25,7 +25,6 @@
       environment: ${ENVIRONMENT}
     - type: sentry
       threshold: ERROR
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
 worldpayDataLocation: ${WORLDPAY_DATA_LOCATION:-file:///app/data/worldpay/GENERIC2ISOCPTISSUERPREPAID.CSV}
```