The `slf4j-mock` 2.2.0 test library was built for SLF4J 1.7. SLF4J 2.0 ignores its `StaticLoggerBinder` and finds no provider, so `LoggerFactory` returns a NOP logger. The mock engine then casts that logger to its `ProxyMock` type and fails. I'm assuming slf4j-mock 2.3.0 is the release that registers an SLF4J 2 provider. I haven't verified that version against the library, so treat this patch as a best guess.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -162,4 +162,4 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
```