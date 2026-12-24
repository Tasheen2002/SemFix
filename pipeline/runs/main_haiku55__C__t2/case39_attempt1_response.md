The failure is a `ConfigurationParsingException` caused by an `UnrecognizedPropertyException` while parsing the `sentry` appender block in `config.yaml`. The newer `dhatim` `dropwizard-sentry` build no longer accepts one of the appender's properties. I believe that property is `stacktraceAppPackages`, but I could not confirm this from the library source, so treat the choice as an inference. The fix removes that property from the config. The dependency stays at `2.0.26-3`. The trade-off is that stack trace frames will no longer be marked as in-app for `uk.gov.pay`, so the in-app mapping may need re-adding under the new property name once it's confirmed.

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
 discoverDataLocation: ${DISCOVER_DATA_LOCATION:-file:///app/data/discover/Merchant_Marketing.csv}
```