The failure comes from mixing SLF4J versions. `slf4j-api` is now 2.0.5, but `logback-classic` is still 1.2.11, which only ships the SLF4J 1.7 `StaticLoggerBinder`. SLF4J 2.x ignores that binder, finds no provider, and falls back to a NOP logger. Tests that cast `LoggerFactory.getLogger(...)` to logback's `Logger` then fail with `ClassCastException`, and the Dropwizard test extensions fail during static initialization.

The fix is to upgrade logback to 1.4.5, which implements the SLF4J 2.x provider interface and is compatible with slf4j-api 2.0.5. I also pin `logback-core` to the same version so the two modules don't drift. The SLF4J dependency stays at 2.0.5.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -186,8 +186,12 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.4.5</version>
         </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.4.5</version>
+        </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
             <artifactId>notifications-java-client</artifactId>
```