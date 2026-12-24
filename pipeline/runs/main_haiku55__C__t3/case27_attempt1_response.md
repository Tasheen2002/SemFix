The failure comes from `slf4j-api` 2.x and `logback-classic` 1.2.11 being on the classpath together. Logback 1.2.x ships the SLF4J 1.7 `StaticLoggerBinder`, which SLF4J 2.x ignores, so SLF4J falls back to the NOP logger. The tests then cast that logger to `ch.qos.logback.classic.Logger` and fail. The fix is to move Logback to 1.4.x, which speaks the SLF4J 2.x provider API. I'm also pinning `logback-core` to the same version so the two modules don't mix. The slf4j-api version stays at 2.0.6.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -1,6 +1,11 @@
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
```