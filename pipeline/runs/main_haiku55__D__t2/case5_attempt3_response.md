The failure comes from `slf4j-mock` 2.2.0, which is an SLF4J 1.x test binding. SLF4J 2.x ignores its `StaticLoggerBinder`, so `LoggerFactory` falls back to `NOPLogger` and the test's cast to `ProxyMock` fails. The fix is to upgrade `slf4j-mock` to a release that provides an SLF4J 2 service provider. I'm assuming 2.3.0 is that release; I haven't verified it against the artifact, so if it doesn't resolve, that version is the first thing to check.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,6 +150,6 @@
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```