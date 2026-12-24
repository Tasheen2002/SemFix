The failure comes from `slf4j-mock` 2.3.0, which was built against the SLF4J 1.7 binding API. With `slf4j-api` 2.0.4, that binding (`StaticLoggerBinder`) is ignored, so `LoggerFactory` falls back to `NOPLogger`. The mock library's annotation engine then fails when it casts that logger to its `ProxyMock` type. The fix is to upgrade `slf4j-mock` to a release that supports SLF4J 2.x, which provides its own `SLF4JServiceProvider`. The test code and the `slf4j-api` version stay unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -245,7 +245,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```