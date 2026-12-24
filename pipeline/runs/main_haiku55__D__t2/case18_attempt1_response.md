The `slf4j-api` 2.0 API discovers providers through `SLF4JServiceProvider`, not the 1.x `StaticLoggerBinder`. `logback-classic` 1.2.11 only provides the 1.x binding, so SLF4J falls back to `NOPLogger`. The tests then cast the root logger to `ch.qos.logback.classic.Logger`, which fails. The fix is to upgrade `logback-classic` to 1.3.5, which ships an SLF4J 2 provider and still runs on Java 8. The `slf4j-api` version stays at 2.0.6.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -95,7 +95,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```