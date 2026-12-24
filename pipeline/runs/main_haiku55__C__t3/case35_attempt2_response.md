The failure is a config-parsing error: the updated `dropwizard-sentry` appender no longer accepts a property the project sets in `config.yaml`. I can't see the full exception message, so I'm inferring the offending property. `stacktraceAppPackages` on the sentry appender is the most likely candidate. Removing it lets the config parse. Stack traces will no longer be limited to `uk.gov.pay` packages, so if the build log shows a different unrecognized property, this patch needs adjusting.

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