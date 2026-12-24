The failure comes from `slf4j-mock` 2.3.0, which is an SLF4J 1.x binding. It ships a `StaticLoggerBinder`, and SLF4J 2.x ignores it, so `LoggerFactory` falls back to `NOPLogger`. The test helper then casts that logger to its `ProxyMock` and fails. The fix is to upgrade `slf4j-mock` to a release built for SLF4J 2.x. I believe 2.4.0 is that release, but I could not verify it against the repository, so it is the main risk in this patch.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -200,7 +200,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```