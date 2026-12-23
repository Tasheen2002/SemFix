The new `slf4j-api` 2.0 no longer binds to the `StaticLoggerBinder` used by `logback-classic` 1.2.x, so SLF4J falls back to the NOP logger. Tests that cast `LoggerFactory.getLogger(...)` to logback's `Logger` then fail. The fix is to upgrade `logback-classic` to a 1.3.x release, which provides an SLF4J 2.x service provider, and keep the SLF4J version as is.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```