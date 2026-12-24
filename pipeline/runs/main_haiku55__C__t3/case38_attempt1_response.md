The dependency bump to slf4j-api 2.0.0 is the cause. Logback 1.2.x only ships an slf4j 1.7 binding (`StaticLoggerBinder`), which slf4j 2.x ignores, so slf4j falls back to NOP. The logunit test helpers then cast the NOP logger to `ch.qos.logback.classic.Logger` and fail. The fix is to move the test logging backend to Logback 1.4.x, which provides the slf4j 2.x `SLF4JServiceProvider` and still targets Java 8. The `logback.version` property drives both `logback-core` and `logback-classic`, so one change covers both.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,5 +47,5 @@
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.4.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
```