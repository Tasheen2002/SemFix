The `slf4j-mock` 2.3.0 test helper only ships a legacy `StaticLoggerBinder`, which slf4j 2.x ignores. With no provider found, SLF4J falls back to `NOPLogger`, so the test's `@Mock Logger` cast to `ProxyMock` fails. The fix is to upgrade `slf4j-mock` to a release that provides an slf4j 2.x `SLF4JServiceProvider`. I haven't verified that 2.4.0 is the exact release with 2.x support, so confirm it resolves before relying on it.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -1,1 +1,1 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
```