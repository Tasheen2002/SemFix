The `slf4j-mock` test library 2.2.0 ships an old SLF4J 1.x binding (`StaticLoggerBinder`), which slf4j-api 2.0.0 ignores. SLF4J therefore falls back to `NOPLogger`, and the test's `ProxyMock` cast fails. The fix is to upgrade `slf4j-mock` to a version that provides a 2.x-compatible provider. The slf4j-api update stays as it is.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -161,3 +161,3 @@
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
```