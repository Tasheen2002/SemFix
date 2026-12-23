The failure comes from `slf4j-mock` 2.2.0, a test helper built for SLF4J 1.7. It registers its logger factory through the old `StaticLoggerBinder`, which SLF4J 2.x ignores. With no provider found, `LoggerFactory` falls back to `NOPLogger`, and the mock engine's cast to `ProxyMock` fails. The fix is to move the test dependency to the SLF4J 2-compatible `slf4j-mock` release, 2.3.0, and keep the `slf4j-api` 2.0.2 update.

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