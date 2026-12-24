The slf4j 2.0 API discovers providers through `ServiceLoader`, but logback 1.2.11 only ships the legacy 1.7 `StaticLoggerBinder`. slf4j therefore falls back to `NOPLogger`, and the tests' casts to `ch.qos.logback.classic.Logger` fail. Upgrading logback to 1.3.x, which implements the slf4j 2.0 provider interface, restores a real logback logger. The slf4j-api version stays at 2.0.0. Both logback artifacts use the shared `${logback.version}` property, so one change covers them.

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