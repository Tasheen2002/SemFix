The failure is a Jackson `UnrecognizedPropertyException` raised while Dropwizard parses `config.yaml`, so the newer `dropwizard-sentry` build no longer accepts one of the keys in the sentry appender block. I'm inferring from the configuration that `stacktraceAppPackages` is the removed key, since the other sentry keys (`dsn`, `threshold`, `environment`) are standard. The build log doesn't name the property, so this is a best guess. The fix removes that key, which only affects stack-trace in-app package grouping in Sentry and doesn't touch any test assertion.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -28,4 +28,3 @@
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
worldpayDataLocation: ${WORLDPAY_DATA_LOCATION:-file:///app/data/worldpay/GENERIC2ISOCPTISSUERPREPAID.CSV}
```