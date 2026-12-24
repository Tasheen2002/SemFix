The 2.2.0 release of `slf4j-mock` only ships a legacy `StaticLoggerBinder`, which SLF4J 2.x ignores. `LoggerFactory` therefore falls back to `NOPLogger`, and the mock engine's cast to `ProxyMock` fails. The fix is to move `slf4j-mock` to a release that provides an SLF4J 2.x service provider (2.3.0 is the version I believe added this support; I have not verified it against the artifact). The `slf4j-api` upgrade stays in place.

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