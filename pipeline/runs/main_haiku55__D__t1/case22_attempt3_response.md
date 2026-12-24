The failure comes from `slf4j-mock` 2.2.0, which ships an SLF4J 1.x binding (`org.slf4j.impl.StaticLoggerBinder`). SLF4J 2.0.0 ignores that binding and falls back to `NOPLogger`, so the test code's cast to `ProxyMock` fails. The fix is a companion upgrade of the test-scoped `slf4j-mock` to a release that provides an SLF4J 2 service provider. I have not verified that 2.3.0 is that release, so the build must confirm it.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -180,7 +180,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```