The dependency bump to slf4j-api 2.0.1 leaves no SLF4J 2.x-compatible logging provider on the classpath. The project still pulls in logback-classic 1.2.11, which only speaks SLF4J 1.7, so SLF4J falls back to `NOPLogger`. The test code then casts that to `ch.qos.logback.classic.Logger` and fails. The fix is to upgrade logback-classic to 1.3.5, an SLF4J 2 provider, matching the validated fix for this same slf4j version. The slf4j-api dependency stays at 2.0.1.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -199,4 +199,4 @@
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
```