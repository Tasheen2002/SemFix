The failure comes from a binding mismatch. slf4j-api 2.0.x no longer finds the logback 1.2.x `StaticLoggerBinder`, so it falls back to the NOP logger. The tests then cast `LoggerFactory.getLogger(ROOT)` to logback's `Logger`, which throws `ClassCastException`. The fix is to upgrade `logback-classic` to 1.4.14, which targets SLF4J 2.0 and runs on Java 8. Its `logback-core` dependency follows transitively, and the dependency-management entry for slf4j-api stays at 2.0.6.

I could not see the exact line numbers of the `logback-classic` entry in `pom.xml` (part of the file was omitted), so the hunk header offset is approximate. The context lines are copied from the file as shown.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -125,7 +125,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.4.14</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```