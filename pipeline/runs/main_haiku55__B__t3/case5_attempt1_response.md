The failure comes from the test-scope `org.simplify4u:slf4j-mock:2.2.0`, which only ships an SLF4J 1.x `StaticLoggerBinder`. With slf4j-api 2.x that binding is ignored, so `LoggerFactory` falls back to `NOPLogger`, and the test's cast to `ProxyMock` fails. I'm bumping `slf4j-mock` to 2.3.0, which I believe adds an SLF4J 2 `SLF4JServiceProvider`. I haven't verified that release against this build, so confirm it resolves and the two test classes pass. The slf4j-api upgrade stays in place.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -188,4 +188,4 @@
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
```