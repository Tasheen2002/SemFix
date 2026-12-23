The cause is `slf4j-mock` 2.2.0. It ships the SLF4J 1.7 `StaticLoggerBinder`, which slf4j-api 2.x ignores. `LoggerFactory` therefore falls back to `NOPLogger`, and the test's logger mock can't cast it to `ProxyMock`. The fix is to move `slf4j-mock` to a release that provides the SLF4J 2.x service provider (2.3.0), keeping `slf4j-api` at 2.0.2.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -128,7 +128,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```