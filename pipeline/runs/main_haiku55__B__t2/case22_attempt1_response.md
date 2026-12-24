The `slf4j-mock` 2.2.0 test binding is an SLF4J 1.x provider (`StaticLoggerBinder`). With slf4j-api 2.0.0 it is ignored, so `LoggerFactory` falls back to `NOPLogger`, and the tests' cast to `ProxyMock` fails. The fix is to upgrade `slf4j-mock` to a version that registers an SLF4J 2 provider. I believe 2.3.0 is that release, but I have not verified it against Maven Central. The `slf4j-api` version stays at 2.0.0.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,9 +150,9 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```