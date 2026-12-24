The `slf4j-mock` 2.3.0 test helper provides its logger through the SLF4J 1.7 `StaticLoggerBinder` mechanism. SLF4J 2.x no longer uses that binder, finds no provider, and falls back to `NOPLogger`. The tests then cast that logger to `ProxyMock`, which fails. The fix is to upgrade `slf4j-mock` to a release built for SLF4J 2.x (I'm assuming 2.4.0 is that release; verify it resolves before merging). The `slf4j-api` 2.0.4 upgrade stays in place.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -1,5 +1,5 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
```