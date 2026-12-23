The `ProxyMock` cast fails because `slf4j-mock` 2.2.0 is an SLF4J 1.7 binding. It ships a `StaticLoggerBinder`, which SLF4J 2.x ignores, so SLF4J falls back to `NOPLogger`. I'm upgrading the test-scoped `slf4j-mock` to 2.3.0, which I believe provides an SLF4J 2 `SLF4JServiceProvider`, so the test logger is a `ProxyMock` again. This is untested: I haven't confirmed that 2.3.0 is SLF4J 2 compatible. The `slf4j-api` version stays at 2.0.2, and no test code is changed.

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