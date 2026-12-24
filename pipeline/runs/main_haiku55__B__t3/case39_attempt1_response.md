The new `dropwizard-sentry` appender factory rejects at least one property in the `sentry` appender block of `config.yaml`, so Dropwizard fails to parse the configuration. I can't see the library's new schema, so I'm inferring the culprit from the appender's properties. `stacktraceAppPackages` is the most likely one to have been dropped or renamed. Removing it lets the configuration parse. If the test still fails with an `UnrecognizedPropertyException`, the rejected property is probably `environment` instead, and that would be the next thing to check against the 2.0.26-3 sources.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -28,4 +28,3 @@
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
EOF
```