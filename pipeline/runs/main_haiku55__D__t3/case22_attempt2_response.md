The failure comes from the test-scoped `org.simplify4u:slf4j-mock:2.2.0`. It is an SLF4J 1.x mock that ships its own `org.slf4j.impl.StaticLoggerBinder`. SLF4J 2.x ignores that binding, so `LoggerFactory` returns `NOPLogger`, and the mock's `LoggerAnnotationEngine` fails when it casts that logger to `ProxyMock`. The fix is to upgrade `slf4j-mock` to a release that targets SLF4J 2. This is a POM-only change, and the `slf4j-api` version stays at 2.0.0.

I have not verified the exact `slf4j-mock` release that adds SLF4J 2 support, so `2.3.0` is my best assumption. The hunk's line numbers are also estimated from the POM as shown, so the context lines are the part to trust when applying it.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -193,7 +193,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```