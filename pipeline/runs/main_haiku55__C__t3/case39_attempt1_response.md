The failure is a config-parsing error: `UnrecognizedPropertyException` is raised for a key in the Sentry appender block of `config.yaml`. The updated `dhatim` fork appears to no longer accept `stacktraceAppPackages`. I can't inspect the jar here, so this is an inference from the error. The fix drops that key so the appender config parses, while the dependency stays at `2.0.26-3`.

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
 discoverDataLocation: ${DISCOVER_DATA_LOCATION:-file:///app/data/discover/Merchant_Marketing.csv}
```