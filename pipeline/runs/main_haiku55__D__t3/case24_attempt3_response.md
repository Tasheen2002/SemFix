The `slf4j-mock` 2.3.0 test library registers its logger mock through the SLF4J 1.x `StaticLoggerBinder`. SLF4J 2.x ignores that binding, so `LoggerFactory` returns `NOPLogger`, and the mock engine's cast to `ProxyMock` fails. The fix is to upgrade `slf4j-mock` to a release that provides an SLF4J 2 service provider. I believe 2.4.0 is that release, but I could not verify it here, so the version is the part to check first.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -181,7 +181,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
             <!-- dependency coverage -->
```