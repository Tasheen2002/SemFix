The failure comes from `slf4j-mock` 2.2.0, which is an SLF4J 1.x binding (`StaticLoggerBinder`). With `slf4j-api` 2.0.0 it is ignored, so `LoggerFactory` falls back to `NOPLogger`. The mock library's `LoggerAnnotationEngine` then casts that logger to its `ProxyMock` and fails. The fix is to upgrade `slf4j-mock` to a release that provides an SLF4J 2 service provider (2.3.0), keeping the dependency update intact. I haven't verified the exact version against the build, so treat 2.3.0 as the expected fix to confirm with the test run.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -178,6 +178,6 @@
             </dependency>
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
             </dependency>
```