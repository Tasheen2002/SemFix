The new `dropwizard-sentry` release no longer accepts the `stacktraceAppPackages` key on the `sentry` appender. Jackson therefore fails on an unknown property while Dropwizard parses `config.yaml` for `CardIdResourceITest`. I can't inspect the library jar, so this is my best inference from the error rather than a confirmed diagnosis. The fix removes that key and keeps the dependency at `2.0.28-3`. The `environment` and `dsn` keys are kept because the error points to an unrecognized property, not a missing type. If the stack trace names a different property, that key would need the same treatment.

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