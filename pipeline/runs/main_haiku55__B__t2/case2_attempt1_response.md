The failure comes from the logback binding. `logback-classic` 1.2.11 is still on the test classpath, but it targets SLF4J 1.x. With slf4j-api 2.0.4 it is ignored, so `LoggerFactory` falls back to `NOPLogger`, and the tests' cast to `ch.qos.logback.classic.Logger` fails. The fix is to upgrade logback-classic to 1.3.5, an SLF4J 2 provider, in the dependencyManagement section. The slf4j-api update itself stays in place.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -124,7 +124,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```