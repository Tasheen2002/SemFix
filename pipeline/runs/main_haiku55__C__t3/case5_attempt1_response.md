The `slf4j-mock:2.2.0` test dependency ships an SLF4J 1.7 `StaticLoggerBinder`. SLF4J 2.x ignores that binder, so `LoggerFactory` falls back to `NOPLogger`, and the tests that cast the logger to the mock's `ProxyMock` fail. Upgrading `slf4j-mock` to a release that provides an SLF4J 2 service provider should restore the mock logger. The version 2.3.0 is my best recollection of that release and is not verified here.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -1,1 +1,1 @@
@@ -186,7 +186,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```