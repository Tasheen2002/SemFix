The new `slf4j-api` 2.0.0 discovers logging backends through `SLF4JServiceProvider`, not the legacy `StaticLoggerBinder`. The test-scoped `slf4j-mock` 2.2.0 only ships the legacy binder, so SLF4J ignores it, falls back to `NOPLogger`, and the injected `ProxyMock` cast fails. The fix is to upgrade `slf4j-mock` to a release that provides an SLF4J 2 service provider (2.3.0). This is a companion dependency upgrade, which the rules allow, and the test code stays unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -140,7 +140,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```