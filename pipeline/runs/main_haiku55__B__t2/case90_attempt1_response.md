The 2.0.x `slf4j-api` no longer binds to the SLF4J 1.x binding that logback 1.2.11 ships (`StaticLoggerBinder`), so it falls back to `NOPLogger`. The tests then cast the logger to `ch.qos.logback.classic.Logger` and fail. The fix is to move the test logging backend to logback 1.3.x, which provides an SLF4J 2 provider. I chose 1.3.5 rather than the latest 1.3.x because it should pair cleanly with the pinned `slf4j-api` 2.0.5. Both `logback-core` and `logback-classic` use the shared `logback.version` property, so one change keeps them aligned.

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