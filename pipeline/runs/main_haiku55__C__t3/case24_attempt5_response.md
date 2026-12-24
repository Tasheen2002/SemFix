The 2.x `slf4j-api` ignores the `StaticLoggerBinder` that `slf4j-mock` 2.3.0 provides, so SLF4J falls back to `NOPLogger` and the mock's logger injection fails with the `ClassCastException`. The fix is to upgrade `slf4j-mock` to a release that supports SLF4J 2.x. I'm assuming 2.4.0 is that release, and I haven't verified it against the repository.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -182,6 +182,6 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
```