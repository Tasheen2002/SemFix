The failure comes from the SLF4J 2 provider mismatch. slf4j-api 2.0.2 no longer binds to SLF4J 1.x providers, and the project's logback-classic 1.2.11 is an SLF4J 1.x binding, so SLF4J ignores it and falls back to `NOPLogger`. The tests then cast that logger to `ch.qos.logback.classic.Logger` and fail. The fix is to upgrade the logback modules to 1.3.x, which provides an SLF4J 2 binding. The project targets Java 8, and logback 1.3.x still supports Java 8. The `logback.version` property drives both `logback-core` and `logback-classic`, so one change covers both. This follows the validated companion-upgrade pattern from past case 1.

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