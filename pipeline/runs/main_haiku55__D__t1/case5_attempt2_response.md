The `ClassCastException` means SLF4J 2.x found no provider and fell back to `NOPLogger`. The test support library `slf4j-mock` 2.2.0 only ships an SLF4J 1.x binding (`StaticLoggerBinder`), which slf4j-api 2.x ignores. The fix is to upgrade `slf4j-mock` to a release that registers an SLF4J 2 `SLF4JServiceProvider`. I'm assuming 2.3.0 is that release, but I haven't verified it, and the previous attempt's failure suggests the version choice needs checking. The `slf4j-api` version stays at 2.0.2.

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