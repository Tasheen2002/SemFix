The `slf4j-api` 2.0.1 upgrade has no binding on the classpath. The only binding present is `logback-classic` 1.2.11, which targets SLF4J 1.7 and is ignored, so SLF4J falls back to NOP and the test's cast to the Logback `Logger` fails. The previous attempt left `logback-core` at 1.2.11, which produced the `EnvUtil.logbackVersion()` mismatch. The fix is to move `logback-classic` to 1.3.5, which implements the SLF4J 2.0 provider API, and pin `logback-core` to the same version so the two modules stay consistent. The `slf4j-api` version stays at 2.0.1.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -1,8 +1,12 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
+        </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.3.5</version>
         </dependency>
```