The slf4j-mock 2.2.0 test library only ships the SLF4J 1.x `StaticLoggerBinder`. SLF4J 2.x ignores that binder and falls back to `NOPLogger`, so the mock logger engine's cast fails. The fix is to move the test-scoped `slf4j-mock` to a release that provides an SLF4J 2.x service provider. I have not verified the exact version, so treat 2.4.0 as a best guess that needs a build run to confirm.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -185,4 +185,4 @@
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.4.0</version>
             </dependency>
```