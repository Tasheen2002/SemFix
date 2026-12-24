The `slf4j-api` 2.0.0 release discovers logging backends through the `SLF4JServiceProvider` mechanism, and it ignores the old `StaticLoggerBinder` used by logback 1.2.x. The test classpath therefore falls back to the NOP factory, and the test's cast to `LoggerContext` fails. Upgrading the test-scoped `logback-classic` to 1.3.5, which is the logback line that supports SLF4J 2.x, restores a real `LoggerContext`. The dependency management is the only place the version is declared, so this one change covers all modules.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -140,7 +140,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
                 <scope>test</scope>
             </dependency>
             <dependency>
```