The config's sentry appender sets `stacktraceAppPackages`, which the updated `dropwizard-sentry` (2.0.28-8) appears to no longer accept. Dropwizard fails to parse the config with an `UnrecognizedPropertyException`. I can't inspect the library's source here, so this is my best inference from the error, not a confirmed property rename. The patch removes that property so the configuration parses again. If the property was renamed rather than dropped, the new name should be used instead, and that should be checked against the library's documentation.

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