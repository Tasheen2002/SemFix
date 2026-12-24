The dhatim `2.0.28-3` sentry appender no longer accepts every property the old one did, so Dropwizard's config parsing fails on the `sentry` appender in `config.yaml`. The error text doesn't name the property, so I inferred it from the appender block. I'm assuming `stacktraceAppPackages` is the unrecognized key; if the error names a different property, that line is the one to change. The fix removes that key, which only affects which stack frames Sentry highlights and no test asserts on it. The updated dependency stays at `2.0.28-3`.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -28,4 +28,3 @@ logging:
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
 worldpayDataLocation: ${WORLDPAY_DATA_LOCATION:-file:///app/data/worldpay/GENERIC2ISOCPTISSUERPREPAID.CSV}
```