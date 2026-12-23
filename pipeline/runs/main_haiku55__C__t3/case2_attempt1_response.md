The failure comes from the logging binding. slf4j-api 2.x no longer uses the `StaticLoggerBinder` mechanism that logback 1.2.x provides, so it ignores the binding and falls back to `NOPLogger`. The tests then cast that logger to logback's `Logger`, which throws. Upgrading logback-classic to 1.3.x, which provides an SLF4J 2 binding and still targets Java 8 as this project requires, should restore a real logback logger. The test code and the slf4j version stay unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -137,5 +137,5 @@
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.14</version>
             </dependency>
             <dependency>
```