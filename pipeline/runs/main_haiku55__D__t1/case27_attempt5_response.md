The failure comes from slf4j-api 2.0.x, which no longer finds the SLF4J 1.7-era `StaticLoggerBinder` in logback-classic 1.2.11. It falls back to `NOPLogger`, so the test's `(Logger) LoggerFactory.getLogger(...)` cast fails and every test class that initializes logging breaks. The fix is to upgrade logback-classic to 1.3.16, an SLF4J 2 provider that the knowledge base validated. I changed only the version line in `pom.xml`.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.16</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```