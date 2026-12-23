The `slf4j-mock` test helper 2.2.0 was built for SLF4J 1.7. With `slf4j-api` 2.0.2 it no longer binds, so SLF4J falls back to `NOPLogger` and the mock's annotation engine fails its cast to `ProxyMock`. The fix is to upgrade `slf4j-mock` to a release that supports SLF4J 2.x, which keeps the required `slf4j-api` 2.0.2 and leaves the test code unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```