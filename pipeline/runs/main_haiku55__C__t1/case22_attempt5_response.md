The failure comes from the test-only `slf4j-mock` 2.2.0 library. It was built for SLF4J 1.7 and ships a `StaticLoggerBinder`, which SLF4J 2.x ignores. With no provider found, SLF4J falls back to `NOPLogger`, and the mock's annotation engine then fails when it casts that logger to its `ProxyMock` type. The fix is to upgrade `slf4j-mock` to a release built for SLF4J 2.x (2.3.0). The `slf4j-api` version stays at 2.0.0.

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