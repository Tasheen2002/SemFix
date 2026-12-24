The failure comes from the test-scoped `slf4j-mock` 2.3.0. It is an SLF4J-1 test binding: its `LoggerAnnotationEngine` casts `LoggerFactory.getLogger(...)` to its own `ProxyMock`. With slf4j-api 2.x it no longer gets picked up, so SLF4J falls back to `NOPLogger` and the cast fails. The fix is to upgrade the companion test dependency `slf4j-mock` to the SLF4J-2-compatible release 2.4.0. The main code and the tests stay unchanged.

I haven't verified that 2.4.0 is the exact release that adds SLF4J 2 support, so the build should be checked.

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