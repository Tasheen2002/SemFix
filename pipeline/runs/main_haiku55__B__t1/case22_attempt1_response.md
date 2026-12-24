The `slf4j-mock` 2.2.0 test dependency ships an SLF4J 1.x binding (`StaticLoggerBinder`). SLF4J 2.0 ignores that binding and falls back to `NOPLogger`, so the mock's `ProxyMock` cast fails. The fix is to upgrade the test-scoped `slf4j-mock` to a release that supports SLF4J 2. I believe 2.3.0 is that release, but I have not verified it against the repository, so confirm it resolves before relying on it. `slf4j-api` stays at 2.0.0.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -165,7 +165,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```