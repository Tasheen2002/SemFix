The breakage comes from `slf4j-mock` 2.2.0. It only ships a legacy `StaticLoggerBinder` binding, and SLF4J 2.x ignores that. With no provider found, `LoggerFactory` returns `NOPLogger`, and the mock library's `LoggerAnnotationEngine` then fails when it casts that logger to `ProxyMock`. The fix is to upgrade the test-scoped `slf4j-mock` to a release that provides an SLF4J 2 service provider. I haven't verified the exact release number against the repository, so 2.3.0 is my best estimate.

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