The failure comes from `slf4j-mock` 2.2.0, which was built for SLF4J 1.x. It ships a `StaticLoggerBinder` that SLF4J 2 ignores, so `LoggerFactory` falls back to `NOPLogger`, and the mock's `LoggerAnnotationEngine` then casts that logger to `ProxyMock` and fails. The fix is to upgrade `slf4j-mock` to a release that registers an SLF4J 2 provider. The main dependency stays at 2.0.0. I have not verified that 2.3.0 is the exact release with SLF4J 2 support, so the build should be checked.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -183,7 +183,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```