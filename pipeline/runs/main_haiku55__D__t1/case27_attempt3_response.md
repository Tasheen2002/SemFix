The slf4j-api 2.0.6 upgrade is SLF4J 2.x, which doesn't recognize the logback 1.2.x provider (`StaticLoggerBinder`), so SLF4J falls back to NOP and the tests' cast to logback's `Logger` fails. I'm upgrading `logback-classic` to 1.3.5, an SLF4J 2 provider, as in the validated past fix. The slf4j-api dependency stays at 2.0.6.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -180,6 +180,6 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
```