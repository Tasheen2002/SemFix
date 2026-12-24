The sentry appender in `config.yaml` uses a property (`stacktraceAppPackages`) that the new `dropwizard-sentry` version does not recognize, so Dropwizard's config parser rejects the file. I can't confirm the exact renamed or removed field from the material provided, so this patch removes the unrecognized key. The dependency stays at `2.0.26-3`, and the change touches only the config resource. If the new version renamed the option rather than dropping it, the corresponding new name should be used to keep the stack-trace package filtering.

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