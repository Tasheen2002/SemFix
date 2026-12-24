The failure comes from the test-scoped `slf4j-mock` 2.3.0. It is built for SLF4J 1.7 and ships a `StaticLoggerBinder`, which SLF4J 2.x ignores. With no provider found, SLF4J falls back to `NOPLogger`, so the test's cast to `ProxyMock` fails. The fix is to upgrade `slf4j-mock` to a release that supports SLF4J 2.x. I'm recalling that 2.4.0 adds the 2.x service-provider binding, but I haven't verified it, so check that the build resolves it. The `slf4j-api` version stays at 2.0.4.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -182,4 +182,4 @@
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
```