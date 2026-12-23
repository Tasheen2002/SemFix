The `ClassCastException` comes from `slf4j-mock` 2.2.0, which only supports SLF4J 1.7.x. It registers its mock through the old `org.slf4j.impl.StaticLoggerBinder`, which SLF4J 2.x ignores, so `LoggerFactory` returns a `NOPLogger` and the mock engine's cast fails. The fix is to upgrade `slf4j-mock` to a release that supports SLF4J 2.x (2.3.0), keeping the test code unchanged. I have not verified that 2.3.0 is the exact release that adds 2.x support, so this patch should be checked against a build.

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