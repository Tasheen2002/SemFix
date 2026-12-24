The failure comes from `slf4j-mock` 2.2.0. It is an SLF4J 1.7 provider (`StaticLoggerBinder`), so SLF4J 2.0.0 ignores it, `LoggerFactory` falls back to `NOPLogger`, and the mock engine's cast to `ProxyMock` fails. The fix is to move the test-scoped `slf4j-mock` to a release that registers an SLF4J 2.x service provider. I haven't verified the exact release, so 2.3.0 is my best choice and the build should be checked against it.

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