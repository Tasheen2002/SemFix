The failure comes from `slf4j-mock` 2.2.0. It ships an SLF4J 1.x `StaticLoggerBinder`, which SLF4J 2.0.0 ignores, so the test logger falls back to `NOPLogger` and the cast to `ProxyMock` fails. I'm upgrading `slf4j-mock` to 2.3.0, which I believe adds an SLF4J 2 `SLF4JServiceProvider` so the mock logger is picked up again. The test code is unchanged and `slf4j-api` stays at 2.0.0. I haven't verified the 2.3.0 release against this project, so check that the test run uses it.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```