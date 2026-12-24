The failure comes from the test-only `org.simplify4u:slf4j-mock:2.3.0`. It ships an SLF4J 1.x `StaticLoggerBinder`, which SLF4J 2.0.4 ignores. SLF4J then falls back to `NOPLogger`, and `LoggerAnnotationEngine` fails when it casts that logger to `ProxyMock`. The fix is to upgrade `slf4j-mock` to a release that provides an SLF4J 2 service provider. I chose 2.4.0 from memory without checking it against the repository, so verify that version exists and supports SLF4J 2 before relying on it.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -186,7 +186,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```