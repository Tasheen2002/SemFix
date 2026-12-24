The slf4j-api 2.x line no longer binds to logback 1.2.x, which only speaks SLF4J 1.x. SLF4J 2 finds no provider, falls back to `NOPLogger`, and the test's `(Logger) LoggerFactory.getLogger(...)` cast fails. I'm upgrading logback-classic to 1.3.5, an SLF4J 2 provider, as in the validated past fixes. The POM is the only file changed, and the slf4j-api version stays at 2.0.6.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -113,7 +113,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```