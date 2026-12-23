The breakage comes from logback. The project still uses `logback-classic` 1.2.11, which provides the old `org.slf4j.impl.StaticLoggerBinder` that slf4j 1.7 used. slf4j 2.x ignores that binder and looks for `SLF4JServiceProvider` instead, so it falls back to `NOPLogger`. Tests that cast `LoggerFactory.getLogger(...)` to `ch.qos.logback.classic.Logger` then fail, and the static logging setup in the ServiceResource tests cascades into `ExceptionInInitializerError`.

The fix is to move logback to 1.3.x, which targets SLF4J 2.x and provides the new provider. I pin `logback-core` to the same version so the direct declaration wins over the 1.2.x copy that Dropwizard would otherwise bring in transitively. The slf4j-api version stays at 2.0.1.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,10 +150,15 @@
             <version>1.5.0</version>
         </dependency>
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.3.5</version>
+        </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
             <artifactId>notifications-java-client</artifactId>
```