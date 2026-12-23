The project pins `slf4j-api` to 2.0.1, but `logback-classic` is still 1.2.11, which is an SLF4J 1.7 binding. SLF4J 2 ignores that binding and falls back to `NOPLogger`. `EventMessageHandlerTest` then casts the logger to `ch.qos.logback.classic.Logger` and fails, and the Dropwizard resource tests fail during static initialization. The fix is to upgrade `logback-classic` to 1.3.5, an SLF4J 2-compatible provider. This matches the validated companion upgrade in the knowledge base. The slf4j-api version stays at 2.0.1.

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