The `slf4j-mock` test helper (2.3.0) is an SLF4J 1.x binding. It ships a `StaticLoggerBinder` that SLF4J 2.x ignores, so `LoggerFactory` falls back to `NOPLogger` and the cast to `ProxyMock` fails. I'm upgrading `slf4j-mock` to 2.4.0, which I believe is the SLF4J 2-compatible release, in the managed version. I haven't verified that version exists or that it fully resolves the cast, so the build should be checked.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```