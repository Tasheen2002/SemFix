The new `slf4j-api` 2.0 finds no SLF4J provider on the classpath. The old `logback-classic` 1.2.11 only ships the 1.7-style `StaticLoggerBinder`, which 2.0 ignores, so SLF4J falls back to the NOP logger. The test then casts that to `LoggerContext` and fails. The fix is to upgrade the test-scoped `logback-classic` to 1.3.x, which provides the SLF4J 2.0 `SLF4JServiceProvider`. The test code and its `LoggerContext` usage stay the same, and `slf4j-api` remains at 2.0.0.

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
                 <groupId>junit</groupId>
```