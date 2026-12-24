The dhatim `dropwizard-sentry` 2.0.28-3 appender no longer accepts the `stacktraceAppPackages` key under `logging.appenders` (type `sentry`). Jackson rejects it as an unrecognized property during config parsing, so `CardApi` fails to start in `CardIdResourceITest`. The fix is to drop that key from `config.yaml`. The Sentry DSN, environment, and threshold stay unchanged, and the dependency version is untouched. I haven't run the build against the new artifact, so if the appender exposes a renamed setting instead, that would be the next thing to check.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -29,4 +29,3 @@
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
 worldpayDataLocation: ${WORLDPAY_DATA_LOCATION:-file:///app/data/worldpay/GENERIC2ISOCPTISSUERPREPAID.CSV}
```