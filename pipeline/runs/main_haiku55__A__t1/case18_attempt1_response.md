The `NOPLogger` cast failure comes from a binding mismatch. `slf4j-api` 2.0.x no longer accepts the SLF4J 1.7 binding that `logback-classic` 1.2.11 provides, so SLF4J falls back to the no-op logger, and the tests' cast to logback's `Logger` fails. Upgrading `logback-classic` to 1.3.5, the release line that targets SLF4J 2.x and still supports Java 8, restores a real logback binding. The tests' `Logger` cast then works, and the project's Java 8 target is preserved.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```