The new `slf4j-api` 2.x no longer picks up the `org.slf4j.impl.StaticLoggerBinder` that `slf4j-mock` 2.2.0 provides. That is an SLF4J 1.x binding, so SLF4J falls back to NOPLogger and the mock engine's cast to `ProxyMock` fails. The fix is to move the test dependency to an `slf4j-mock` release that provides an SLF4J 2 service provider. I have not verified which release first added SLF4J 2 support, so `3.0.0` is my best estimate and the build must be re-run to confirm it.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -175,7 +175,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>3.0.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```