The failure comes from `slf4j-mock` 2.2.0, which was built for SLF4J 1.7 and ships a `StaticLoggerBinder`. SLF4J 2.x ignores that binder, so the tests fall back to `NOPLogger`, and the test code's cast to `ProxyMock` fails. The fix is to upgrade the companion test dependency `slf4j-mock` to 2.3.0, which provides an SLF4J 2.x service provider. The `slf4j-api` 2.0.2 update stays in place. I haven't run the build, and the diff assumes a 2.3.0 release exists, so confirm that before merging.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -183,5 +183,5 @@
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
```