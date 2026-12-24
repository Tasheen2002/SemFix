The Sentry appender's configuration no longer matches what `dropwizard-sentry` 2.0.28-8 accepts, so Dropwizard's config parser rejects the YAML with `UnrecognizedPropertyException`. I can't see the jar, so I can't confirm which key is unknown. `stacktraceAppPackages` is the most likely culprit, so I'm removing it. This only changes which packages are treated as "in-app" in Sentry stack traces. It doesn't touch the tests' assertions or the dependency version. If the test log names a different unrecognized field, that key is the one to remove instead.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -28,5 +28,4 @@
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
 worldpayDataLocation: ${WORLDPAY_DATA_LOCATION:-file:///app/data/worldpay/GENERIC2ISOCPTISSUERPREPAID.CSV}
```