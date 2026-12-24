The failure comes from the test-scoped `slf4j-mock` 2.3.0 library. It ships an SLF4J 1.7 `StaticLoggerBinder`, which SLF4J 2.x ignores. SLF4J then falls back to `NOPLogger`, and the mock engine's cast to `ProxyMock` fails. The fix is to upgrade `slf4j-mock` to a release that supports SLF4J 2.x (2.4.0 is the version I'm relying on here). The `slf4j-api` upgrade stays as it is.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,8 +150,8 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```