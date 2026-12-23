The `slf4j-mock` 2.2.0 test dependency is an SLF4J 1.x provider. It ships `org.slf4j.impl.StaticLoggerBinder`, which SLF4J 2.x ignores. SLF4J therefore falls back to `NOPLogger`, and the cast to `ProxyMock` fails. The fix is to upgrade `slf4j-mock` to a build that implements the SLF4J 2 `SLF4JServiceProvider` interface. This follows the companion-upgrade pattern from the knowledge base. I haven't verified that 2.3.0 is published or that it fully covers this project's usage, so the build should be checked after applying it.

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