The new `dropwizard-sentry` build no longer accepts the `stacktraceAppPackages` property on the `sentry` appender, so Dropwizard fails to parse `config.yaml` when the test app starts. I can't see the dependency's source, so I'm inferring this from the error: the property is the Sentry-specific one, and the other Sentry appender keys are standard. The fix removes that line. If the unrecognized property turns out to be a different key, this patch won't resolve the failure.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -27,5 +27,4 @@
       threshold: ERROR
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
 worldpayDataLocation: ${WORLDPAY_DATA_LOCATION:-file:///app/data/worldpay/GENERIC2ISOCPTISSUERPREPAID.CSV}
```