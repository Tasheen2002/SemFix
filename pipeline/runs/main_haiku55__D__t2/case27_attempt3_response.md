The breaking change is that slf4j-api 2.x no longer binds to the old logback 1.2.x provider. Logback 1.2.11 only implements SLF4J 1.7 and is ignored, so `LoggerFactory` falls back to `NOPLogger`. Tests that cast the logger to `ch.qos.logback.classic.Logger` then fail. The fix is a companion upgrade of logback-classic to 1.3.5, an SLF4J 2 provider, in `pom.xml`. The slf4j-api dependency stays at 2.0.6.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -120,7 +120,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```