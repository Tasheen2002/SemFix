The `slf4j-mock` 2.2.0 test helper only registers itself through the SLF4J 1.x `StaticLoggerBinder`. With `slf4j-api` 2.0.2 that binder is ignored, so `LoggerFactory` falls back to `NOPLogger`, and the mock engine's cast to its proxy type fails. The fix is to upgrade `slf4j-mock` to a release that provides an SLF4J 2.x service provider. I'm assuming 2.3.0 is that release; I haven't verified it against the repository. The `slf4j-api` upgrade stays in place.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -137,7 +137,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```