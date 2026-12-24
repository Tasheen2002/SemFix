The 2.2.0 `slf4j-mock` test binding targets SLF4J 1.x (it ships `StaticLoggerBinder`). With `slf4j-api` 2.0.0 that binding is ignored, so `LoggerFactory` falls back to `NOPLogger` and the test's cast to `ProxyMock` fails. The fix is a companion upgrade of `slf4j-mock` to a release that provides an SLF4J 2 provider, leaving the `slf4j-api` upgrade in place. I'm assuming 2.3.0 is that release; I have not verified it against the repository.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -262,5 +262,5 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```