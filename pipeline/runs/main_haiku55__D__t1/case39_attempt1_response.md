The stack trace reports an unrecognized property under the Sentry appender configuration. The newer `dhatim/dropwizard-sentry` build no longer accepts `stacktraceAppPackages`, so Dropwizard fails to parse `config.yaml`. I can't inspect the dependency's source here, so this is inferred from the error type. The patch removes that property from the Sentry appender. Stack-trace app-package filtering is lost, but no test depends on it. If the parse error persists, the unrecognized key is a different one in the same block, and I'd need the dependency's appender factory class to confirm which.

```diff
diff --git a/src/main/resources/config/config.yaml b/src/main/resources/config/config.yaml
--- a/src/main/resources/config/config.yaml
+++ b/src/main/resources/config/config.yaml
@@ -27,5 +27,4 @@
       threshold: ERROR
       dsn: ${SENTRY_DSN:-https://example.com@dummy/1}
       environment: ${ENVIRONMENT}
-      stacktraceAppPackages: ["uk.gov.pay"]
 
```