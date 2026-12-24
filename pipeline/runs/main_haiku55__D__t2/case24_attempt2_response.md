The failure comes from `slf4j-mock` 2.3.0, the test helper that injects mock loggers. It is an SLF4J 1.x binding: it ships a `StaticLoggerBinder`, which SLF4J 2.x ignores. With no SLF4J 2 provider on the classpath, `LoggerFactory` returns `NOPLogger`, and the library's cast to `ProxyMock` fails. The fix is to upgrade `slf4j-mock` to a release that supports SLF4J 2.x. I have not verified the 2.4.0 release, so if the build still fails, this version is the first thing to check.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -137,7 +137,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```