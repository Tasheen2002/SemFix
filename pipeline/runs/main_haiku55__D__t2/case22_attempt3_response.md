The update to slf4j-api 2.0.0 is the cause. SLF4J 2 ignores the old `org.slf4j.impl.StaticLoggerBinder` that `slf4j-mock` 2.2.0 ships. It falls back to `NOPLogger`, so the mock's annotation engine cannot cast loggers to `ProxyMock`. The fix is to upgrade `slf4j-mock` to a release that provides an SLF4J 2 binding (2.3.0), leaving the test code unchanged. I have not verified the 2.3.0 artifact against this build.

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