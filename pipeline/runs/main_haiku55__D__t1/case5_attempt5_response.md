The `slf4j-mock` 2.2.0 test library ships an SLF4J 1.7 binding (`StaticLoggerBinder`). slf4j-api 2.x ignores that binding, so `LoggerFactory` falls back to `NOPLogger`, and the mock engine's cast to `ProxyMock` fails. The fix is a companion upgrade of `slf4j-mock` to 2.3.0, which provides an SLF4J 2 provider. The test sources don't need to change. I haven't verified the 2.3.0 release against this build.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -186,7 +186,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```