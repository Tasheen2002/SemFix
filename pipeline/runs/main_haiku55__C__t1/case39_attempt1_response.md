The failure is a `ConfigurationParsingException` caused by an `UnrecognizedPropertyException`, so the updated `dropwizard-sentry` appender no longer accepts a property that `config.yaml` sets. The sentry appender is the only place the updated dependency is configured, and `stacktraceAppPackages` is the Sentry-specific key most likely to have been renamed or dropped in the new version. I can't inspect the jar here, so this is an inference. The fix removes that key, which only affects stack-trace package grouping in Sentry reports and not the tests.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -27,5 +27,4 @@ logging:
       threshold: ERROR
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
 worldpayDataLocation: ${WORLDPAY_DATA_LOCATION:-file:///app/data/worldpay/GENERIC2ISOCPTISSUERPREPAID.CSV}
```