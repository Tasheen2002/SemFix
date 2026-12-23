The breakage comes from the test-scoped `slf4j-mock` 2.2.0. It is built for SLF4J 1.7 and ships a `StaticLoggerBinder`, which SLF4J 2.x ignores. With no working binding, `LoggerFactory` returns `NOPLogger`, and the mock code's cast to `ProxyMock` fails. The fix is to upgrade `slf4j-mock` to a release that targets SLF4J 2.x. The slf4j-api upgrade stays as it is.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -183,6 +183,6 @@
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```