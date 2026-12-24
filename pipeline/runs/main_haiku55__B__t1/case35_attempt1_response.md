The new `dropwizard-sentry` version no longer accepts the `stacktraceAppPackages` property on the sentry appender, so Dropwizard fails to parse `config/config.yaml` when the test app boots. The error output doesn't name the property, so I'm inferring it from the sentry appender being the only config entry tied to the updated library. I'm removing that line. If the failure persists, the unrecognized property is a different one in that appender block.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -27,4 +27,3 @@ logging:
       threshold: ERROR
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
```