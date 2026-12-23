The SLF4J 2.x API no longer finds the old Logback 1.2.x binding, which only ships the SLF4J 1.7 `StaticLoggerBinder`. SLF4J falls back to `NOPLogger`, so the test's `(Logger) LoggerFactory.getLogger(...)` cast fails. The fix is to upgrade `logback-classic` to 1.3.5, which provides an SLF4J 2 service provider. The slf4j-api dependency stays at 2.0.1.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -190,6 +190,6 @@
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```