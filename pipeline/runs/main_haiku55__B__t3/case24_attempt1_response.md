The failure comes from the test-scoped `slf4j-mock` 2.3.0. It is an SLF4J 1.7 binding (`StaticLoggerBinder`), so SLF4J 2.0.4 ignores it and falls back to `NOPLogger`. The tests then cast that logger to the mock's `ProxyMock` and fail. The fix is a companion upgrade to a slf4j-mock release that binds through the SLF4J 2 provider interface. I believe `org.simplify4u:slf4j-mock:2.4.0` is that release, but I haven't verified it against the repository, so confirm it resolves before relying on this.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -218,7 +218,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```