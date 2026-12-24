slf4j-mock 2.3.0 supplies a legacy `StaticLoggerBinder`. SLF4J 2.x ignores that binder, so `LoggerFactory` falls back to `NOPLogger`, and slf4j-mock's `LoggerAnnotationEngine` fails when it casts that logger to `ProxyMock`. The fix is to upgrade the test companion `slf4j-mock` to a release that supports the SLF4J 2 service-provider mechanism. I have not verified the 2.4.0 release, so this patch depends on that version existing and supporting SLF4J 2.x. The slf4j-api dependency stays at 2.0.4.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -183,4 +183,4 @@
             <groupId>org.simplify4u</groupId>
             <artifactId>slf4j-mock</artifactId>
-            <version>2.3.0</version>
+            <version>2.4.0</version>
         </dependency>
```