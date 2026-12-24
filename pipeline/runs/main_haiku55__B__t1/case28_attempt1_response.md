The dropwizard-sentry update likely dropped or renamed a property in the sentry appender config, so Dropwizard now rejects it as unknown. I can't see the new library's factory class, so I can't confirm which property it is. `stacktraceAppPackages` is the most likely candidate, so this patch removes it from the sentry appender. If the tests still fail with a different property name in the error, that property is the one to remove next. The other config fields (`threshold`, `dsn`, `environment`) are standard appender settings and are left alone.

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
```