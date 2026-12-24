The SLF4J 1.x binding in `slf4j-mock` 2.3.0 (`org.slf4j.impl.StaticLoggerBinder`) is ignored by slf4j-api 2.x, so `LoggerFactory` falls back to `NOPLogger`. The mock engine then casts that logger to `ProxyMock` and fails. The fix is to upgrade `slf4j-mock` to a release that supports SLF4J 2 (2.4.0, which I believe adds SLF4J 2 provider support). The dependency is still managed in the parent POM, so this is a single version change.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -300,7 +300,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```