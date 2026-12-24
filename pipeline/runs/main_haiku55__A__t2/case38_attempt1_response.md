The Java source is fine. The problem is the test-scope logging backend. slf4j-api 2.0.0 discovers providers through `ServiceLoader` and no longer uses the `StaticLoggerBinder` mechanism. logback-classic 1.2.11 only ships the old binder, so slf4j ignores it, falls back to `NOPLogger`, and logunit's `LogCapturer` fails when it casts that to logback's `Logger`. Upgrading logback to the 1.3.x line, which provides a slf4j 2.0 `SLF4JServiceProvider`, restores a working binding. Both logback artifacts use `${logback.version}`, so one property change covers both.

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