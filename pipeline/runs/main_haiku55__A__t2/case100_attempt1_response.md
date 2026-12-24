The new slf4j-api 2.0.0 discovers its backend through `ServiceLoader` (`SLF4JServiceProvider`), not the legacy `StaticLoggerBinder`. The project's logback-classic 1.2.11 only ships the legacy binder, so SLF4J falls back to NOP and `LoggerFactory.getILoggerFactory()` returns `NOPLoggerFactory`, which the test casts to `LoggerContext`. The fix is to upgrade logback-classic to 1.3.x, which provides an SLF4J 2 provider. The test code still works because the logback API it uses (`LoggerContext`, `PatternLayoutEncoder`, `OutputStreamAppender`) is unchanged in 1.3. The slf4j-api dependency stays at 2.0.0.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -127,5 +127,5 @@
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
                 <scope>test</scope>
             </dependency>
```