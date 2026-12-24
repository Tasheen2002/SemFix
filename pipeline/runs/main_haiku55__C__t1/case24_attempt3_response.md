The `slf4j-mock` 2.3.0 test library still ships an SLF4J 1.7 `StaticLoggerBinder`. Under slf4j-api 2.0.4 that binding is ignored, so `LoggerFactory` falls back to `NOPLogger`, and the mock engine's cast to `ProxyMock` fails. I'm bumping `slf4j-mock` to 2.4.0, which I believe provides an SLF4J 2.x provider. The version number is from memory and I haven't been able to verify it against the repository, so if the build still fails with the same cast error, that version is the first thing to check.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -182,7 +182,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```