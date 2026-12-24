The `slf4j-mock` 2.2.0 test binding is an SLF4J 1.x provider (`StaticLoggerBinder`). SLF4J 2.0.0 ignores it, so `LoggerFactory` falls back to `NOPLogger`, and the mock engine's cast to `ProxyMock` fails. The fix is to move the test binding to a release that registers an SLF4J 2 provider. I have not verified the exact version from the Maven repository; 3.0.0 is my best guess for the SLF4J 2 line. The logback change from the previous attempt is dropped because this project has no logback dependency.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -120,7 +120,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>3.0.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```