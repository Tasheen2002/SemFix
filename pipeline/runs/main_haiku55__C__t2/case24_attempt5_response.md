The failure comes from `slf4j-mock` 2.3.0, which ships an SLF4J 1.7 `StaticLoggerBinder`. With `slf4j-api` 2.0.4 that binding is ignored, so SLF4J falls back to `NOPLogger`. The mock's `LoggerAnnotationEngine` then casts that logger to its `ProxyMock` and fails. The fix is to upgrade the test companion `slf4j-mock` to a release that supports SLF4J 2.x, which uses the `SLF4JServiceProvider` mechanism. The slf4j-api dependency stays at 2.0.4 and no tests change.

This assumes `slf4j-mock` 2.4.0 is the SLF4J 2-compatible release. I have not verified that version against the repository.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -182,5 +182,5 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
```