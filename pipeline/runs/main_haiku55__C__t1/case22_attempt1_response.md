The slf4j-api 2.0 line no longer loads the 1.7-style `StaticLoggerBinder` binding that `slf4j-mock` 2.2.0 provides. SLF4J falls back to `NOPLogger`, so the mock's `ProxyMock` cast fails. The fix is to upgrade `slf4j-mock` to a release built for SLF4J 2.x (2.3.0), which is a companion-dependency upgrade and keeps `slf4j-api` at 2.0.0.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -181,5 +181,5 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
```