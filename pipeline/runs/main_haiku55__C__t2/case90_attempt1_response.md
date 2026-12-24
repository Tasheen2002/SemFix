The root cause is a binding mismatch. slf4j-api 2.0.x no longer uses the `StaticLoggerBinder` that logback 1.2.x provides, so SLF4J finds no provider and falls back to `NOPLogger`. The tests' `LogCapturer` then casts that logger to logback's `Logger` and fails. Upgrading the test-scoped logback to 1.3.x, which implements the SLF4J 2.0 provider interface, fixes the binding. I kept 1.3.x rather than 1.4.x because 1.4.x requires Java 11 and this project targets Java 1.8.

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