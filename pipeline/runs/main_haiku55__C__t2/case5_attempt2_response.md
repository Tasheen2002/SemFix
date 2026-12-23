The `slf4j-mock` 2.2.0 jar only ships a legacy SLF4J 1.7 binding (`StaticLoggerBinder`). SLF4J 2.x ignores it, so no provider is found and `LoggerFactory` returns `NOPLogger`. The test-support library's `LoggerAnnotationEngine` then casts that logger to its `ProxyMock` and fails. The fix is to upgrade `slf4j-mock` to a release built for SLF4J 2.x, leaving `slf4j-api` at 2.0.2. I'm assuming 3.0.0 is the SLF4J 2-compatible line; I could not verify that release from the files provided, so treat the version as the point to check first if the build still fails.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -186,9 +186,9 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>3.0.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```