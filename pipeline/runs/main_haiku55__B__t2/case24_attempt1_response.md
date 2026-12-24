The failure comes from the test-scoped `org.simplify4u:slf4j-mock:2.3.0`. It ships an SLF4J 1.7 `StaticLoggerBinder`, which SLF4J 2.x ignores. With no provider found, `LoggerFactory` returns `NOPLogger`, and the tests' cast to `ProxyMock` fails. The fix is a companion upgrade to an slf4j-mock release that targets SLF4J 2 (I'm assuming 2.4.0 is that release; verify it on Maven Central before merging). The slf4j-api upgrade itself stays.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -151,5 +151,5 @@
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
```