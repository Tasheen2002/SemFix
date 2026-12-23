The `slf4j-mock` 2.2.0 test helper was built for SLF4J 1.7. It ships a `StaticLoggerBinder`, which SLF4J 2.x ignores, so no provider is found and the NOP logger is returned. The helper then casts that logger to its own `ProxyMock` and fails. The fix is to upgrade the test-only companion `org.simplify4u:slf4j-mock` to a release that provides an SLF4J 2.x service provider. I'm reasoning from the error pattern rather than from the artifact's contents, so 2.3.0 is my best guess at the first SLF4J 2-compatible release and is not verified. `slf4j-api` stays at 2.0.2.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,5 +150,5 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
```