The SLF4J log shows `slf4j-mock` 2.3.0 ships a `StaticLoggerBinder` for slf4j 1.7.x. Under slf4j-api 2.x that binder is ignored, so the library's logger proxy is never installed, and `LoggerAnnotationEngine` fails when it casts the `NOPLogger` to `ProxyMock`. The fix is to move `slf4j-mock` to a release built for slf4j 2.x (2.4.0), keeping slf4j-api at 2.0.4. I haven't verified this version against the project's build, so treat it as the likely fix rather than a confirmed one.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -181,7 +181,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```