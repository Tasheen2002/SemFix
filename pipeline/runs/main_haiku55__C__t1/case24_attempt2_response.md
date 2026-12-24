The SLF4J 2.x API finds logger providers through `SLF4JServiceProvider` instead of the 1.7 `StaticLoggerBinder`. The test-scoped `slf4j-mock` 2.3.0 only supplies the 1.7-style binder, so SLF4J ignores it and falls back to `NOPLogger`. The mock engine then casts that logger to `ProxyMock` and fails. The fix is to upgrade `slf4j-mock` to a release built for SLF4J 2.x (2.4.0), which provides a 2.x-compatible provider. I haven't verified that 2.4.0 is published, so treat the version as the part to check first.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -183,4 +183,4 @@
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
```