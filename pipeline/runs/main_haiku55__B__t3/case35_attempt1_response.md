The likely cause is that the `dhatim` fork of the Sentry appender no longer accepts the `stacktraceAppPackages` key that `config.yaml` sets, so Dropwizard fails to parse the configuration at startup. I can't see the fork's source, so this is an inference from the error. The fix drops that key. It only controls stack-trace grouping in Sentry reports and doesn't affect any tested behavior. The updated dependency stays in place.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -27,7 +27,6 @@
     - type: sentry
       threshold: ERROR
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
 worldpayDataLocation: ${WORLDPAY_DATA_LOCATION:-file:///app/data/worldpay/GENERIC2ISOCPTISSUERPREPAID.CSV}
 discoverDataLocation: ${DISCOVER_DATA_LOCATION:-file:///app/data/discover/Merchant_Marketing.csv}
```