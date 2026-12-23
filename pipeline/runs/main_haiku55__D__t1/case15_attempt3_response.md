The failing tests all come from SLF4J 2.x finding no compatible provider. The project still uses Logback 1.2.11, which is an SLF4J 1.x binding, so SLF4J falls back to `NOPLogger` and the test's `(Logger) LoggerFactory.getLogger(...)` cast fails. The fix is a companion upgrade of `logback-classic` to 1.3.5, which implements the SLF4J 2 provider interface. `slf4j-api` stays at 2.0.5, and the change is confined to `pom.xml`.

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