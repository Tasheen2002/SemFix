The `slf4j-mock` 2.2.0 test helper ships a legacy `StaticLoggerBinder`, which SLF4J 2.x ignores. With no provider found, `LoggerFactory` falls back to `NOPLogger`, and the test helper's `ProxyMock` cast fails. The fix is to upgrade `slf4j-mock` to a release built for SLF4J 2.x (2.3.0), keeping `slf4j-api` at 2.0.0.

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