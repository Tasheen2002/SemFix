The SLF4J console output shows the cause: `slf4j-mock` 2.2.0 ships an SLF4J 1.x binding (`org.slf4j.impl.StaticLoggerBinder`), and slf4j-api 2.x ignores it. LoggerFactory falls back to `NOPLogger`, which then fails the cast to the mock's `ProxyMock`. The fix is to upgrade the test-scoped `slf4j-mock` to a release that supports SLF4J 2.x. I'm relying on my recollection that 2.3.0 adds that support, and I haven't verified it against the artifact, so the build should be checked after applying.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```