The new `dropwizard-sentry` build appears to no longer accept the `stacktraceAppPackages` property on the `sentry` appender, so Dropwizard's config parser rejects `config.yaml` with `UnrecognizedPropertyException`. I can't inspect the library source here, so this is an inference from the error. The fix removes that property and keeps the dependency at `2.0.28-3`. This drops the custom stack-trace package setting for Sentry, so verify that the library's current equivalent is acceptable if you rely on it.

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