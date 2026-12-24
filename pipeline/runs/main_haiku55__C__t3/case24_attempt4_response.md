The root cause is that `slf4j-mock` 2.3.0 registers its logger through the SLF4J 1.7 `StaticLoggerBinder`. SLF4J 2.x ignores that binding, so `LoggerFactory` falls back to `NOPLogger`, and the mock's `LoggerAnnotationEngine` cannot cast it to `ProxyMock`. The fix is to upgrade `slf4j-mock` to a release built for the SLF4J 2.x provider API (2.4.0). The `slf4j-api` upgrade stays in place. I have not verified that 2.4.0 is available in the repository.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -182,5 +182,5 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
```