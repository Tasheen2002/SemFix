The failure comes from `slf4j-mock` 2.2.0, which ships only a 1.7-style `StaticLoggerBinder`. SLF4J 2.x ignores that binding and falls back to `NOPLogger`, so the test code that expects the `ProxyMock` provider gets the wrong type. The fix is to upgrade `slf4j-mock` to a release that supports SLF4J 2.x, keeping `slf4j-api` at 2.0.2. I have not verified the 2.3.0 release against the project, so the build should be run to confirm it.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -182,7 +182,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```