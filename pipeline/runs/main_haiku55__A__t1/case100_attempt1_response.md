The slf4j 2.0 API discovers logging backends through `ServiceLoader` (`SLF4JServiceProvider`), not the old `StaticLoggerBinder`. The installed `logback-classic` 1.2.11 only ships the 1.7-style binding, so SLF4J falls back to NOP and `LoggerFactory.getILoggerFactory()` returns `NOPLoggerFactory`, which cannot be cast to `LoggerContext`. The fix is to upgrade the companion provider to logback 1.3.5, which implements the slf4j 2.0 provider. The test code's use of `LoggerContext`, `Logger` and `OutputStreamAppender` still works with 1.3.x, and slf4j-api stays at 2.0.0.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -127,6 +127,6 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
                 <scope>test</scope>
             </dependency>
```