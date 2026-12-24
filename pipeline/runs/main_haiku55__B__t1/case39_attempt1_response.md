The new `dropwizard-sentry` build no longer accepts the `stacktraceAppPackages` property on the `sentry` appender, so Dropwizard fails to parse `config.yaml` when the test app starts. I removed that property. I inferred this from the exception type and the sentry appender config, since the log doesn't name the property. If the error persists, the unrecognized key is a different one on that appender.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -27,6 +27,5 @@
     - type: sentry
       threshold: ERROR
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
 worldpayDataLocation: ${WORLDPAY_DATA_LOCATION:-file:///app/data/worldpay/GENERIC2ISOCPTISSUERPREPAID.CSV}
```