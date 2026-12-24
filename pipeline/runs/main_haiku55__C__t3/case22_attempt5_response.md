The `slf4j-mock` 2.2.0 test dependency ships only an SLF4J 1.x `StaticLoggerBinder`. With `slf4j-api` 2.0.0 that binding is ignored, so SLF4J falls back to `NOPLogger`, and the mock's annotation engine then fails when it casts the logger to its `ProxyMock` type. The fix is to upgrade `slf4j-mock` to a release that registers an SLF4J 2.x provider, and keep `slf4j-api` at 2.0.0. I could not verify the exact release from the repository here, so 2.4.0 is my best choice and the version is the thing to check if the build still fails.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -230,4 +230,4 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.4.0</version>
             </dependency>
```