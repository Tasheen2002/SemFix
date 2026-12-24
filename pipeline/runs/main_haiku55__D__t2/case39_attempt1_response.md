The failure is a `ConfigurationParsingException` caused by an `UnrecognizedPropertyException`, so the newer `dhatim` sentry appender no longer accepts one of the properties under `logging.appenders[type=sentry]`. The most likely culprit is `stacktraceAppPackages`, which the newer sentry-java based appender no longer supports. I can't confirm this from the jar, so this patch removes that property, which lets the config parse. The cost is that in-app stack trace grouping is lost; the other sentry settings stay as they are.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -27,7 +27,6 @@
       threshold: ERROR
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
 worldpayDataLocation: ${WORLDPAY_DATA_LOCATION:-file:///app/data/worldpay/GENERIC2ISOCPTISSUERPREPAID.CSV}
 discoverDataLocation: ${DISCOVER_DATA_LOCATION:-file:///app/data/discover/Merchant_Marketing.csv}
```