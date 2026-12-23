The `slf4j-mock` 2.2.0 test binding is an SLF4J 1.x provider (it ships `org/slf4j/impl/StaticLoggerBinder`). SLF4J 2.0.2 ignores it, so `LoggerFactory` falls back to `NOPLogger`, and the cast to `ProxyMock` fails. The fix is to upgrade the test-only companion dependency to a release that registers an SLF4J 2 provider. I'm relying on my recollection that `org.simplify4u:slf4j-mock:2.3.0` added SLF4J 2 support, and I haven't verified that version exists, so check it before relying on this patch. The `slf4j-api` version stays at 2.0.2.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -160,7 +160,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```