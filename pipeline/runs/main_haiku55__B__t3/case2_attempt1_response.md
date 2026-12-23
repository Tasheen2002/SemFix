SLF4J 2.x no longer accepts the SLF4J 1.x binding. The project's `logback-classic 1.2.11` is only an SLF4J 1.x provider, so SLF4J 2.0.4 ignores it and falls back to `NOPLogger`. The tests then cast the root logger to `ch.qos.logback.classic.Logger` and fail. The fix is to upgrade `logback-classic` in `dependencyManagement` to 1.3.5, which provides SLF4J 2 bindings and still runs on Java 8. The slf4j-api update stays as is.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -128,7 +128,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```