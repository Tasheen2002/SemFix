The failure comes from the SLF4J 2.x provider mechanism. `slf4j-api` 2.0.0 discovers backends through `SLF4JServiceProvider` and ignores the legacy `StaticLoggerBinder` that `logback-classic` 1.2.x ships. With no provider found, SLF4J falls back to NOP, so `LoggerFactory.getILoggerFactory()` returns a `NOPLoggerFactory` and the test's cast to `LoggerContext` fails. The fix is to upgrade `logback-classic` to a 1.3.x release, which provides the SLF4J 2 service provider and keeps the `LoggerContext` the tests rely on. The dependency and test code stay unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -125,6 +125,6 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
                 <scope>test</scope>
             </dependency>
```