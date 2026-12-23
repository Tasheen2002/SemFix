The `slf4j-mock` 2.2.0 test library only ships an SLF4J 1.x provider (`org.slf4j.impl.StaticLoggerBinder`). With slf4j-api 2.x that binding is ignored, so `LoggerFactory` falls back to `NOPLogger` and the mock engine's cast fails. The fix is to upgrade `slf4j-mock` to a release that provides an SLF4J 2 service provider, keeping slf4j-api at 2.0.2. I have not verified that 2.3.0 is the exact release with SLF4J 2 support, so the build has to confirm it.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -104,7 +104,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```