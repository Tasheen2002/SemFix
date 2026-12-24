The new `dropwizard-sentry` build rejects the `stacktraceAppPackages` property in the Sentry appender config, so Dropwizard fails to parse `config.yaml` when the test app starts. I couldn't see the full exception text, so this is inferred from the failing property rather than confirmed. The fix removes that property from the config. This drops the custom app-package stacktrace filter for Sentry, which only affects how stack traces are grouped in Sentry, not the logging or card lookup behavior.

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