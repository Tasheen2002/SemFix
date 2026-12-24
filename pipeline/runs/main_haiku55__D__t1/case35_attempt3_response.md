The dhatim `dropwizard-sentry` 2.0.28-3 build no longer accepts some of the properties in the `sentry` appender block of `config.yaml`, so Jackson fails with `UnrecognizedPropertyException` when the configuration is parsed. The logstash appender is unaffected. I can't inspect the dependency's source from here, so I'm removing the two sentry-specific properties (`environment` and `stacktraceAppPackages`). Only the sentry appender's Sentry-side tagging and in-app package filtering are lost, and the tests don't depend on them. If you want them back, re-add them under the names the new version expects.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -26,7 +26,5 @@
     - type: sentry
       threshold: ERROR
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
-      environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
 worldpayDataLocation: ${WORLDPAY_DATA_LOCATION:-file:///app/data/worldpay/GENERIC2ISOCPTISSUERPREPAID.CSV}
```