The failure comes from `org.simplify4u:slf4j-mock:2.2.0`. It is an SLF4J 1.x binding (`StaticLoggerBinder`), so slf4j-api 2.0.0 ignores it and falls back to `NOPLogger`. The test helper then casts the logger to `ProxyMock` and fails. The fix is a companion upgrade of `slf4j-mock` to a release that registers an SLF4J 2 provider. I'm assuming 2.3.0 is that release, since I haven't verified it against the project's test helper.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -170,7 +170,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```