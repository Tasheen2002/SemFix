The SLF4J 1.x binding bundled in `slf4j-mock` 2.3.0 is ignored by slf4j-api 2.x, so `LoggerFactory` returns `NOPLogger` and the mock engine's cast to `ProxyMock` fails. The fix is to move `slf4j-mock` to a release built for SLF4J 2 (2.4.0, which I believe ships an SLF4J 2 provider). I haven't verified that version against this project, so treat it as the likely fix. The change is a version bump in `dependencyManagement`, and the test code is unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```