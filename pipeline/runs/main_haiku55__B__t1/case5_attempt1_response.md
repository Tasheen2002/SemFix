The `slf4j-mock` 2.2.0 test binding only provides the SLF4J 1.x `StaticLoggerBinder`. SLF4J 2.x ignores it, so `LoggerFactory` falls back to `NOPLogger` and the test's cast to `ProxyMock` fails. The fix is to upgrade the test binding to a release that ships an SLF4J 2 provider (`slf4j-mock` 2.3.0). The version number is from memory and I haven't checked it against the repository, so confirm it resolves before relying on this.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -181,7 +181,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```