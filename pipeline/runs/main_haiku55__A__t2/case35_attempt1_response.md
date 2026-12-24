The new `dropwizard-sentry` release rejects one of the properties in the Sentry appender block of `config.yaml`, so Dropwizard fails to parse the config when the app boots. I can't see the library's new schema, so I'm inferring the culprit: `stacktraceAppPackages` is the Sentry-specific option most likely to have been renamed or removed. The patch drops that line so the appender config parses. If the test still fails with `UnrecognizedPropertyException`, the offending key is probably `environment` or `dsn`, and that key would need the same treatment.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -27,6 +27,5 @@
       threshold: ERROR
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
 worldpayDataLocation: ${WORLDPAY_DATA_LOCATION:-file:///app/data/worldpay/GENERIC2ISOCPTISSUERPREPAID.CSV}
```