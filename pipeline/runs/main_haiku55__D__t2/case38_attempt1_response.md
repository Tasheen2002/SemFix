The failure is a provider mismatch. `slf4j-api` 2.0.0 ignores the SLF4J 1.x binding `logback-classic` 1.2.11 (it warns "Class path contains SLF4J bindings targeting slf4j-api versions prior to 1.8"), so it falls back to `NOPLogger`. The tests then cast that logger to a Logback `Logger` and fail. Upgrading the Logback test provider to 1.3.x, which targets SLF4J 2, lets slf4j-api find a real binding. The `logback.version` property drives both `logback-core` and `logback-classic`, so one change covers both.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,5 +47,5 @@
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.4</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
```