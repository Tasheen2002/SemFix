The `slf4j-api` upgrade to 2.0.1 leaves `logback-classic` 1.2.11 on the classpath. That version is an SLF4J 1.7 binding, so SLF4J 2 ignores it and falls back to `NOPLogger`. The tests then cast the logger to `ch.qos.logback.classic.Logger` and fail. The fix is to upgrade `logback-classic` to 1.3.5, which is an SLF4J 2 provider and matches the validated fix in the knowledge base. The dependency is declared directly in `<dependencies>`, so only its version line changes. `slf4j-api` stays at 2.0.1.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -105,7 +105,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```