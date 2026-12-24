The `slf4j-api` 2.x line no longer binds to the old logback 1.2.11 (an SLF4J 1.x provider). SLF4J 2 ignores that binding and falls back to `NOPLogger`, so the tests' cast to `ch.qos.logback.classic.Logger` fails. The fix is to upgrade the managed `logback-classic` version to 1.3.5, which provides the SLF4J 2 binding. It still runs on Java 8, matching `project.source` 1.8.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -115,7 +115,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```