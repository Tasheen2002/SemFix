The dependency-management entry for `org.simplify4u:slf4j-mock` pins 2.3.0, which is an SLF4J 1.x binding. It ships `org.slf4j.impl.StaticLoggerBinder`, and SLF4J 2.x ignores that binding. With no provider found, `LoggerFactory` returns `NOPLogger`, and the test code then casts it to `ProxyMock`, which fails. The fix is to move `slf4j-mock` to a release that targets SLF4J 2 (2.4.0 is my best recollection of that release; I could not verify it from the files provided). The updated `slf4j-api` stays at 2.0.4.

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