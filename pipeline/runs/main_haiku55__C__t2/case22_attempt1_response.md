The slf4j-api 2.0 line replaces the 1.x `StaticLoggerBinder` lookup with a `SLF4JServiceProvider` service lookup. The old `slf4j-mock` 2.2.0 only registers a 1.x binder, so SLF4J ignores it and falls back to `NOPLogger`. The test-side cast to `ProxyMock` then fails. The fix is to upgrade `slf4j-mock` to a release that provides a 2.x service provider. I haven't verified that 2.3.0 is the exact release that adds this support, so check it against the published artifact before relying on it.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -168,7 +168,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```