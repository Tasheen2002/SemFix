The dependency bump to slf4j-api 2.0.5 leaves the test classpath with `logback-classic` 1.2.11, which only ships the old SLF4J 1.7 `StaticLoggerBinder`. SLF4J 2.x ignores that binding and falls back to `NOPLogger`. The tests' `LogCapturer` (logunit-logback) then casts the logger to `ch.qos.logback.classic.Logger` and fails. Moving logback to 1.3.x, which implements the SLF4J 2 provider interface and still targets Java 8, restores a real logging provider. Both `logback-core` and `logback-classic` use the `${logback.version}` property, so one change covers both.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,4 +47,4 @@
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
```