The slf4j-api upgrade to 2.0.0 is a binding mismatch. Logback 1.2.x only provides an SLF4J 1.x binding (`StaticLoggerBinder`), which SLF4J 2 ignores, so no provider is found and it falls back to `NOPLogger`. The tests then fail when they cast the logger to logback's `Logger`. The fix is to move the test logging backend to logback 1.3.4, which provides an SLF4J 2 `SLF4JServiceProvider`. Logback 1.3.x still supports Java 8, which this project targets. The `logback.version` property drives both `logback-core` and `logback-classic`, so one change covers both. The slf4j-api dependency stays at 2.0.0.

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