The failure comes from `slf4j-mock` 2.2.0, which ships only an SLF4J 1.x binding (`StaticLoggerBinder`). SLF4J 2.0.0 ignores that binding and falls back to `NOPLogger`, so the mock's annotation engine cannot cast the logger to its `ProxyMock` type. I'm upgrading `slf4j-mock` to 2.3.0, which I believe adds SLF4J 2 provider support. I haven't verified that version against the artifact, so the build should be checked. `slf4j-api` stays at 2.0.0.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -196,7 +196,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```