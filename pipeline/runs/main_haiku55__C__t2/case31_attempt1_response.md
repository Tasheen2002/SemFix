The breakage comes from the logging backend, not from the code. slf4j-api 2.x no longer binds to logback 1.2.x, which still ships the 1.7-style `StaticLoggerBinder`. slf4j therefore falls back to `NOPLogger`, and `LogCapturer` fails when it casts the logger to logback's `Logger`. The fix is to upgrade logback to 1.4.x, which is built against slf4j 2.x and still runs on Java 8. The slf4j dependency stays at 2.0.4.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,7 +46,7 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.4.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```