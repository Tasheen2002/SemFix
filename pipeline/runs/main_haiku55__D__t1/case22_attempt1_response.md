The new `slf4j-api` 2.0.0 no longer loads SLF4J 1.x bindings. The test-scoped `slf4j-mock` 2.2.0 still ships the old `StaticLoggerBinder`, so SLF4J ignores it and falls back to `NOPLogger`. The tests then fail when they cast that logger to `ProxyMock`. The fix is a companion upgrade of `slf4j-mock` to a release that provides an SLF4J 2 service provider. I have not verified that 2.3.0 exists or contains that provider, so the build should be checked.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -146,11 +146,11 @@
             <dependency>
                 <groupId>org.mockito</groupId>
                 <artifactId>mockito-junit-jupiter</artifactId>
                 <version>${mockito.version}</version>
             </dependency>
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```