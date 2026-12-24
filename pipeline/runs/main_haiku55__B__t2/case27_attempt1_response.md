The dependency update moved `slf4j-api` to 2.0.x, which no longer recognizes the SLF4J 1.7 binding in `logback-classic 1.2.11`. SLF4J falls back to NOPLogger, so the test's `(Logger) LoggerFactory.getLogger(...)` cast fails and the Dropwizard test extensions fail to initialize. The fix is to upgrade `logback-classic` to 1.3.16, an SLF4J 2 provider, as in the validated past case. The slf4j-api version stays at 2.0.6.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -158,7 +158,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.16</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```