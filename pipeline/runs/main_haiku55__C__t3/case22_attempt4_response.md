The failure comes from the `slf4j-mock` test helper, not from the project code. `slf4j-mock` 2.2.0 only provides an SLF4J 1.7 binding. With slf4j-api 2.0.0 it is ignored, so `LoggerFactory` falls back to `NOPLogger`, and the mock's Mockito extension then casts that logger to its `ProxyMock` and fails. The fix is to upgrade `slf4j-mock` to a release that supports SLF4J 2.x (2.3.0), so its provider is picked up and the logger it creates is a `ProxyMock`. The tests and their assertions stay unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -181,5 +181,5 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
```