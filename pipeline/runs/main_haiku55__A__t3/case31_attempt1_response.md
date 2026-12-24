The new slf4j-api 2.0.4 no longer binds to logback 1.2.x, which only supports the 1.7 API. With no provider found, SLF4J falls back to its NOP logger, and LogUnit's `LogCapturer` then fails casting that logger to logback's `Logger`. Upgrading `logback.version` to 1.3.5, the logback line that targets the SLF4J 2.x API and still runs on Java 8, gives SLF4J a compatible provider. The change is in the pom only, so the test code is untouched.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,5 +47,5 @@
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
```