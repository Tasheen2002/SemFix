The SLF4J 2.x API discovers providers through `org.slf4j.spi.SLF4JServiceProvider`, not the 1.x `StaticLoggerBinder`. The project still has `logback-classic` 1.2.11, which only ships the 1.x binder, so SLF4J finds no provider and falls back to `NOPLogger`. `LoggerFactory.getLogger(...)` then returns a `NOPLogger`, and the `(Logger)` cast in `EventMessageHandlerTest` throws `ClassCastException`. The static initializers of the `ServiceResource*Test` classes fail the same way ("Unable to acquire the logger context").

The fix keeps `slf4j-api` at 2.0.6 and upgrades `logback-classic` to 1.4.5, which provides the SLF4J 2 provider. I also pin `logback-core` to the same version so Maven does not resolve a mismatched 1.2.x core through Dropwizard's transitive dependency.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -170,7 +170,12 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.4.5</version>
+        </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.4.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```