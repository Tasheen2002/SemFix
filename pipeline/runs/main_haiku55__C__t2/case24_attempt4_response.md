The failure comes from the SLF4J 2.x provider lookup. `slf4j-mock` 2.3.0 ships a legacy `org.slf4j.impl.StaticLoggerBinder`, which slf4j-api 2.x ignores. SLF4J therefore falls back to `NOPLogger`, and the test's `Logger` spy cannot be cast to `ProxyMock`. The fix is to upgrade the test-scoped companion `slf4j-mock` to a release that registers a 2.x `SLF4JServiceProvider`. I'm assuming 2.4.0 is that release. The `slf4j-api` dependency stays at 2.0.4.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -187,5 +187,5 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
```