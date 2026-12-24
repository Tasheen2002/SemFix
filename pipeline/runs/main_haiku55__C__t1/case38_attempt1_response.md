The failure comes from the logging backend. slf4j-api 2.0.0 uses the service-provider mechanism and no longer recognizes the old `StaticLoggerBinder` binding in logback 1.2.11, so it falls back to `NOPLogger`. The logunit `LogCapturer` tests then cast that logger to a logback `Logger` and fail. Upgrading logback to 1.4.x, which ships a slf4j 2.0-compatible provider, fixes this. The direct slf4j-api declaration stays at 2.0.0, so the dependency update is kept.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,4 +47,4 @@
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.4.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
```