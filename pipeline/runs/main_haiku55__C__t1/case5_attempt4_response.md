The break comes from `slf4j-mock` 2.2.0, which is built for SLF4J 1.7 and registers its provider through `StaticLoggerBinder`. SLF4J 2.x ignores that binding, so `LoggerFactory` falls back to `NOPLogger` and the mock engine's cast fails. The fix is to move `slf4j-mock` to a release that supports SLF4J 2.x. The dependency version is managed in `dependencyManagement`, so the change is a single version bump. I have not been able to verify the exact release against the SLF4J 2 provider mechanism, so this is the most likely fix rather than a confirmed one.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -163,7 +163,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```