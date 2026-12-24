The new `dropwizard-sentry` build rejects a property in the sentry appender block of `config.yaml`, so Dropwizard fails to parse the configuration before the app starts. The likely culprit is `stacktraceAppPackages`, which I believe was renamed or dropped in that release. I can't confirm this from the files provided, so this patch removes that key to make the config parse again. The sentry appender's stack-trace package filtering will fall back to defaults. If the new library has an equivalent option under a different name, that is the better long-term fix.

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