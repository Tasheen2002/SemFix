The dependency update tightened the Sentry appender's configuration handling, and `stacktraceAppPackages` in `config.yaml` is now rejected as an unrecognized property during Dropwizard config parsing. I can't see the new library's source, so I'm inferring the offending key from the error. The fix removes that key from the test configuration and leaves the Sentry appender and its other settings unchanged. If the parser rejects a different key, the same approach applies to that one.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -28,5 +28,4 @@
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
 worldpayDataLocation: ${WORLDPAY_DATA_LOCATION:-file:///app/data/worldpay/GENERIC2ISOCPTISSUERPREPAID.CSV}
```