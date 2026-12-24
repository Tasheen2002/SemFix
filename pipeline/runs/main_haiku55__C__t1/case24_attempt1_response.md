The failure comes from `slf4j-mock` 2.3.0, which ships an SLF4J 1.7 `StaticLoggerBinder`. With `slf4j-api` 2.0.4 that binder is ignored, so `LoggerFactory` falls back to `NOPLogger`. The test's `@Spy`/`@Mock` Logger injection then fails when it casts that logger to `ProxyMock`. The fix is to upgrade the test companion `slf4j-mock` to a release built for SLF4J 2.x, which is allowed as a companion dependency upgrade. I haven't verified that 2.4.0 is the release with SLF4J 2 support. Treat that version as the assumption to check first.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -182,7 +182,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```