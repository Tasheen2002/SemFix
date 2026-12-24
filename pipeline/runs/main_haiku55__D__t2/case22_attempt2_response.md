The failure comes from the test helper, not the application code. `org.simplify4u:slf4j-mock:2.2.0` only registers a legacy SLF4J 1.x `StaticLoggerBinder`. SLF4J 2.0.0 ignores that binding, so `LoggerFactory` falls back to `NOPLogger`, and slf4j-mock's Mockito `LoggerAnnotationEngine` then fails when it casts that logger to its `ProxyMock` type. The fix is to upgrade slf4j-mock to a release that ships an SLF4J 2 provider. The test-scoped mock wiring stays in place, so the tests keep their current behavior.

I could not verify the exact slf4j-mock release from the repository. `2.4.0` is my best choice; if the build still reports NOPLogger, the next step is a newer slf4j-mock release that provides `SLF4JServiceProvider`.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -186,6 +186,6 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.4.0</version>
             </dependency>
 
```