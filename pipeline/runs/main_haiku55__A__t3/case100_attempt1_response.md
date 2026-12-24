The `slf4j-api` 2.0.0 upgrade uses the ServiceLoader-based provider lookup. The test classpath only has `logback-classic` 1.2.11, which is built for slf4j 1.7 and ships the old `StaticLoggerBinder`, so slf4j ignores it and falls back to NOP. The test then casts `NOPLoggerFactory` to `LoggerContext` and fails. The fix is to upgrade the test-scoped logback to 1.4.x, which provides an slf4j 2.0 binding. The `LoggerContext`, `OutputStreamAppender`, and `PatternLayoutEncoder` APIs the test uses still exist there.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -128,5 +128,5 @@
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.4.5</version>
                 <scope>test</scope>
             </dependency>
```