The slf4j-api 2.x line no longer loads the 1.7-style `StaticLoggerBinder` that `slf4j-mock` 2.2.0 provides. SLF4J therefore falls back to the NOP logger, and the test's `ProxyMock` cast fails. The fix is to upgrade `slf4j-mock` to 2.3.0, which provides an SLF4J 2.x service provider. I haven't run the build, and the hunk line numbers were counted by hand, so the patch may need an offset adjustment.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -181,6 +181,6 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```