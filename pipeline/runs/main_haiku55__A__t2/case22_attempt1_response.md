The slf4j-mock 2.2.0 test dependency only ships a pre-1.8 `StaticLoggerBinder`. SLF4J 2.0.0 ignores it and falls back to `NOPLogger`, so the test helper's cast to `ProxyMock` fails. I'm upgrading slf4j-mock to 2.3.0, which I believe adds SLF4J 2.x support, so it registers a provider that SLF4J 2 can discover. The version is not verified here, so confirm it resolves and that the two failing tests pass.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -176,7 +176,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```