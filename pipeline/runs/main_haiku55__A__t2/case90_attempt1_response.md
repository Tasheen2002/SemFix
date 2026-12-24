The 2.0.x line of slf4j-api no longer binds to logback 1.2.x. Logback 1.2.11 was built for slf4j 1.7, so SLF4J ignores its binding and falls back to the NOP logger. The tests' `LogCapturer` then casts the logger to `ch.qos.logback.classic.Logger` and fails. The fix is to upgrade logback to 1.3.x, the line that targets SLF4J 2.0. I chose 1.3.5 rather than 1.4.x because the project targets Java 8, and 1.4.x requires Java 11.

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