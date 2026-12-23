The new `slf4j-api` 2.x no longer picks up the `StaticLoggerBinder` that `slf4j-mock` 2.2.0 provides, since that binder targets the 1.7 API. SLF4J falls back to `NOPLogger`, so the test's injected `ProxyMock` cast fails. The fix is to upgrade the test companion `slf4j-mock` to a release built for SLF4J 2.x (2.3.0, which I believe ships an SLF4J 2 service provider). I haven't run the build to confirm that version exists and resolves.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -182,5 +182,5 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
```