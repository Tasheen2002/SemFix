The project pins `slf4j-api` to 2.0.5, but `logback-classic` is still 1.2.11, which is an SLF4J 1.x binding. SLF4J 2 ignores it, finds no provider, and falls back to `NOPLogger`. The tests then cast the logger to `ch.qos.logback.classic.Logger` and fail. The fix is to move the test logging backend to logback 1.3.x, which is the SLF4J 2 provider, by updating the shared `logback.version` property that drives both `logback-core` and `logback-classic`. I chose 1.3.5 because it targets the SLF4J 2.0.x line and still supports Java 8.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,7 +46,7 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```