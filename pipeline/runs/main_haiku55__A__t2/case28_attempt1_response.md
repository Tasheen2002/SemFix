The new `dropwizard-sentry` build rejects at least one property in the `sentry` appender block, so Dropwizard fails to parse the configuration before any test runs. The error log doesn't name the property. I'm assuming it is `stacktraceAppPackages`, which the newer appender no longer accepts. The fix removes that property from `config.yaml` and keeps the dependency at `2.0.28-8`. If the build still reports an unrecognized property, the next candidate to check is `environment` on the same appender.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -29,3 +29,2 @@
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
```