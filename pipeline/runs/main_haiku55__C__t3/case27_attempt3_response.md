The failure comes from mixing SLF4J 2.x with Logback 1.2.11. Logback 1.2.x ships the old `StaticLoggerBinder` binding for SLF4J 1.7, so SLF4J 2.0.6 ignores it and falls back to the NOP logger. The tests then cast that NOP logger to `ch.qos.logback.classic.Logger`, which fails. The fix is to upgrade Logback to 1.3.5, the release line that implements the SLF4J 2 provider interface, and pin `logback-core` to the same version so the two artifacts stay aligned. The SLF4J dependency stays at 2.0.6.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -158,5 +158,10 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.3.5</version>
+        </dependency>
```