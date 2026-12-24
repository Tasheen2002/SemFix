The breakage comes from slf4j 2.x and logback 1.2.x being incompatible: logback 1.2.x only exposes the slf4j 1.7 `StaticLoggerBinder`, so slf4j 2 falls back to NOP and the tests' `(Logger)` cast fails. The fix is to move logback to a 1.4.x release that provides the slf4j 2 service provider. The previous attempt left `logback-core` at 1.2.11 while `logback-classic` moved, which produced the `NoSuchMethodError` on `EnvUtil.logbackVersion()`. This patch pins `logback-core` to the same version as `logback-classic`. The hunk line numbers are approximate, so it may need a fuzzy apply.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -210,6 +210,11 @@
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
```