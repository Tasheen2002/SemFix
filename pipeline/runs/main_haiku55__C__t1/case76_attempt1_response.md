The failure comes from mixing SLF4J versions. `slf4j-api` 2.0.2 looks for a provider through the SLF4J 2.x `SLF4JServiceProvider` mechanism. `logback-classic` 1.2.11 only ships the 1.7-style `StaticLoggerBinder`, so SLF4J ignores it and falls back to `NOPLogger`. The logunit `LogCapturer` then casts that logger to logback's `Logger`, which causes the `ClassCastException`.

The fix is to move logback to the 1.3.x line, which is built for SLF4J 2.x and still runs on Java 8. Logback 1.2.x is the last line that targets SLF4J 1.7, so a patch release of 1.2 would not help. Both `logback-core` and `logback-classic` use the `${logback.version}` property, so one change upgrades both.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,7 +46,7 @@
 		<project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```