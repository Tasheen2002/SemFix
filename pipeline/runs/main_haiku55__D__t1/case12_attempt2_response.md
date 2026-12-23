The NOP fallback happens because logback 1.2.x only binds to SLF4J 1.7, so the project needs an SLF4J 2 provider. The previous patch bumped only `logback-classic` to 1.3.16. Its transitive `logback-core` stayed at 1.2.11, which lacks `EnvUtil.logbackVersion()`, so the provider failed with `NoSuchMethodError`. This patch bumps `logback-classic` to 1.3.16 and adds an explicit `logback-core` 1.3.16 so the two modules match. The `slf4j-api` 2.0.1 pin is kept.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -170,5 +170,10 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.16</version>
         </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.3.16</version>
+        </dependency>
```