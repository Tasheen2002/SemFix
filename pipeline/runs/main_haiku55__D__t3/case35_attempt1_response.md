The sentry appender block in `config.yaml` no longer parses under `dropwizard-sentry` 2.0.28-3, so Dropwizard fails at startup with an `UnrecognizedPropertyException`. The likely culprit is the `stacktraceAppPackages` property, which the newer artifact no longer accepts. I can't confirm the exact field from the failure excerpt or inspect the library jar, so this is a best guess. Removing the property lets the configuration load. The only effect is on how Sentry classifies in-app stack frames, and the tests don't check Sentry.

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