The new slf4j-api 2.0.5 looks for an SLF4J 2.x provider. The project's logback-classic 1.2.11 only ships an SLF4J 1.x binding (`StaticLoggerBinder`), which slf4j 2 ignores, so SLF4J falls back to `NOPLogger`. The test then casts that to `ch.qos.logback.classic.Logger` and fails. The fix is to upgrade logback-classic to 1.3.5, which provides an SLF4J 2 binding and is compatible with slf4j-api 2.0.5. The dependency update itself is kept.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -200,7 +200,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```