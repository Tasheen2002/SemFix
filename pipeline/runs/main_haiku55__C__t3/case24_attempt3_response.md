The failure comes from `slf4j-mock` 2.3.0, which ships a SLF4J 1.7 binding (`org.slf4j.impl.StaticLoggerBinder`). SLF4J 2.x ignores that binding and falls back to `NOPLogger`. The mock's `LoggerAnnotationEngine` then casts that logger to its `ProxyMock` type, which fails. The fix is to upgrade `slf4j-mock` to a release built for SLF4J 2.x (2.4.0 is my best recollection; I could not verify it against the repository, so confirm it resolves). The slf4j-api upgrade stays in place.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -181,6 +181,6 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
```