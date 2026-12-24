The failure is a configuration parsing error in the Sentry appender block of `config.yaml`. Dropwizard rejects one of its properties under the new `dropwizard-sentry` build, so it no longer recognizes that key. I couldn't confirm the exact property name from the log, so this patch assumes the culprit is `stacktraceAppPackages`, the only Sentry-specific key beyond the common `dsn`/`environment`/`threshold`. The patch removes that key so the config parses. If the build log names a different property, that one should be removed or renamed instead. The dependency version stays at `2.0.28-8`.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -27,5 +27,4 @@ logging:
     - type: sentry
       threshold: ERROR
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
 worldpayDataLocation: ${WORLDPAY_DATA_LOCATION:-file:///app/data/worldpay/GENERIC2ISOCPTISSUERPREPAID.CSV}
```