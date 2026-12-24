The failure comes from `org.simplify4u:slf4j-mock:2.3.0`, the test-scoped SLF4J 1.x logger mock. Its `StaticLoggerBinder` is ignored by slf4j-api 2.x, so `LoggerFactory` falls back to `NOPLogger` and the tests' cast to `ProxyMock` fails. The fix is to upgrade the mock to a release that registers an SLF4J 2 provider (`slf4j-mock` 2.4.0), keeping slf4j-api at 2.0.4. The test code and assertions stay the same.

I have not run the build, and the `2.4.0` version is from memory rather than checked against the repository, so confirm it resolves before merging. The hunk line numbers are estimated; the context lines match the pom as shown.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -181,5 +181,5 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
```