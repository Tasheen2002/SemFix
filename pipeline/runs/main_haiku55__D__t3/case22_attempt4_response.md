The SLF4J 2.0.0 runtime ignores the old `StaticLoggerBinder` binding that `slf4j-mock` 2.2.0 ships. SLF4J then falls back to `NOPLogger`, and the mock's annotation engine fails when it casts that logger to its own `ProxyMock`. The fix is to upgrade `slf4j-mock` to a release that targets SLF4J 2 (2.3.0), so its provider is discovered and the logger is a proxy. The version bump is untested here.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -182,5 +182,5 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
```