The failure comes from the `slf4j-mock` test helper. Version 2.3.0 is an SLF4J 1.x binding (it ships `StaticLoggerBinder`). SLF4J 2.x ignores that binding, so `LoggerFactory` falls back to `NOPLogger`, and the helper's cast to `ProxyMock` fails. The fix is to move `slf4j-mock` to a release that targets SLF4J 2. I'm relying on my recollection that 2.4.0 is that release, and I did not verify it against the repository, so the test run should confirm it.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -187,5 +187,5 @@
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
```