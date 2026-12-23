The failure is a provider mismatch. `slf4j-api` is now 2.0.1, but the only binding on the classpath is `logback-classic` 1.2.11, which targets SLF4J 1.7. SLF4J 2 ignores it and falls back to `NOPLogger`, so the `(Logger)` cast in the tests fails. The fix is to upgrade `logback-classic` to 1.3.5, an SLF4J 2 provider. This matches the validated fix for the same SLF4J 2.0.1 upgrade in the knowledge base. The `slf4j-api` version stays at 2.0.1.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,4 +150,4 @@
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
```