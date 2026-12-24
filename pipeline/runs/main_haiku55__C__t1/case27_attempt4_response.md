The `slf4j-api` 2.0.x jar no longer binds to the old `logback-classic` 1.2.11, which only ships the 1.7-style `StaticLoggerBinder`. SLF4J therefore falls back to a NOP logger, and the tests' cast to `ch.qos.logback.classic.Logger` fails. The fix is to upgrade `logback-classic` to 1.3.5, which implements the SLF4J 2.x `SLF4JServiceProvider` and is compatible with Java 8+. The `slf4j-api` version stays at 2.0.6.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -168,5 +168,5 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```