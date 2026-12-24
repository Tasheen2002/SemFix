The 2.0.x SLF4J API only discovers providers through `SLF4JServiceProvider`. Logback 1.2.x ships the old `StaticLoggerBinder`, so SLF4J ignores it and falls back to NOP. The test then casts the NOP logger to Logback's `Logger` and fails. The previous attempt also left `logback-core` at a different version from `logback-classic`, which caused the `EnvUtil.logbackVersion()` NoSuchMethodError. The fix is to move Logback to 1.4.5, which supports SLF4J 2, and pin `logback-core` to the same version so the two modules stay in sync.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,5 +150,10 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.4.5</version>
+        </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.4.5</version>
         </dependency>
```