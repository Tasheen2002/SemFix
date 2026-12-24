The failure comes from `logback-classic` 1.2.11. It ships the old SLF4J 1.x binder (`org.slf4j.impl.StaticLoggerBinder`), which SLF4J 2.x ignores. SLF4J therefore falls back to the NOP logger, and the tests that cast `LoggerFactory.getLogger(...)` to the Logback `Logger` fail. The fix is to upgrade `logback-classic` to 1.3.x, which is the Logback line that works with SLF4J 2.x. The SLF4J upgrade itself is kept.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -158,3 +158,3 @@
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
```