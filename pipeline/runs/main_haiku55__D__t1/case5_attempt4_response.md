The 2.2.0 `slf4j-mock` jar is an SLF4J 1.x binding (it ships `org/slf4j/impl/StaticLoggerBinder`). SLF4J 2.0.2 ignores it and falls back to `NOPLogger`, so the test library's `LoggerAnnotationEngine` cannot cast the logger to its `ProxyMock`. The fix is the companion upgrade of `slf4j-mock` to a release built for SLF4J 2 (2.3.0), which keeps the test code unchanged. I'm not fully certain 2.3.0 is the first SLF4J-2-compatible release, so verify it resolves and the tests pass.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,4 +150,4 @@
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
```