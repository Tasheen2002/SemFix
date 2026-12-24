The dhatim `dropwizard-sentry` 2.0.28-3 build rejects a property in the `sentry` appender block, and Jackson fails the config parse before any test runs. The error does not name the property, so I can't confirm which key changed. I'm assuming it is `stacktraceAppPackages`, the sentry-specific key most likely to have been renamed or dropped. Removing it lets the configuration parse. It only affects which stack frames are treated as in-app for Sentry grouping, so no test depends on it. If the failure persists, the rejected key is a different one and I'd need the full exception message.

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