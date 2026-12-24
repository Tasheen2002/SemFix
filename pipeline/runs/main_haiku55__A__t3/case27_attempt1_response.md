The `slf4j-api` 2.0.x line no longer finds bindings through the old `org.slf4j.impl.StaticLoggerBinder` mechanism. It uses `SLF4JServiceProvider` instead. The project still has `logback-classic` 1.2.11, which only provides the 1.7-style binder, so SLF4J ignores it and falls back to `NOPLogger`. The tests then cast that logger to logback's `Logger` and fail. The fix is to upgrade `logback-classic` to a 1.3.x release, which targets SLF4J 2.x. Its `logback-core` comes along transitively at the same version, so it wins over the 1.2.11 copy pulled in through Dropwizard.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -200,7 +200,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```