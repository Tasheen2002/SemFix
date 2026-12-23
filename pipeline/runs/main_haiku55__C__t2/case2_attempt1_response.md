The failure comes from the logging setup. slf4j-api 2.0.x no longer finds the `StaticLoggerBinder` that logback-classic 1.2.x provides, so it falls back to a NOP logger. The tests then cast that logger to `ch.qos.logback.classic.Logger` and fail. The fix is to upgrade logback-classic to 1.4.14, which ships an slf4j 2.x service provider and works with slf4j-api 2.0.4. The slf4j version stays as it is.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.4.14</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```