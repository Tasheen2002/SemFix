The failure comes from `slf4j-mock` 2.2.0, which was built for SLF4J 1.7. It supplies a legacy `StaticLoggerBinder`, and SLF4J 2.0 ignores it ("Ignoring binding ... prior to 1.8"). SLF4J therefore falls back to `NOPLogger`, and the mock engine's cast to `ProxyMock` fails. The fix is to upgrade the test-scoped `slf4j-mock` to a release that registers an SLF4J 2.x service provider. The `slf4j-api` upgrade stays as it is.

I'm not certain of the exact version number. This patch assumes 2.4.0 is the first `slf4j-mock` release with SLF4J 2 support, so it should be checked against Maven Central before merging.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -123,7 +123,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```