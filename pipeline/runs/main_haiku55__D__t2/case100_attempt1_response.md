The `slf4j-api` 2.0.0 release no longer binds to logback 1.2.x, which only ships an SLF4J 1.x binding (`org.slf4j.impl.StaticLoggerBinder`). SLF4J 2 finds no provider and falls back to `NOPLoggerFactory`, so the test's cast of `LoggerFactory.getILoggerFactory()` to `LoggerContext` fails. The fix is a companion upgrade of the test-scoped `logback-classic` to 1.3.5, which is an SLF4J 2 provider. The `slf4j-api` pin stays at 2.0.0.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
                 <scope>test</scope>
             </dependency>
             <dependency>
```