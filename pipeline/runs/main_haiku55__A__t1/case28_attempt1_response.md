The new `dropwizard-sentry` build rejects a property in the Sentry appender block of `config.yaml` that the previous version accepted, so Dropwizard fails to parse the config before any test runs. I can't confirm the exact property name from the truncated log, so this patch assumes it is `stacktraceAppPackages` and removes it. Stack-trace app-package grouping in Sentry is lost, but the dependency stays at the new version and the tests can load the config. If the log names a different property, the same one-line removal applies to that key instead.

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