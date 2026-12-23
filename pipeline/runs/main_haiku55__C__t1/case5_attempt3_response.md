The 2.x `slf4j-api` no longer binds through the legacy `StaticLoggerBinder`, which `slf4j-mock` 2.2.0 relies on. SLF4J therefore falls back to `NOPLogger`, and the mock's annotation engine fails when it casts that logger to `ProxyMock`. The fix is to upgrade `slf4j-mock` to a release that ships an SLF4J 2 service provider. I have not verified the exact release number against the repository, so 2.3.0 is my best choice for a 2.x-compatible version.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -182,7 +182,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```