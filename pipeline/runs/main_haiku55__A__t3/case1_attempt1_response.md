The failure comes from mixing SLF4J 2.x with Logback 1.2.x. `slf4j-api` 2.0.3 no longer finds the 1.7-era `StaticLoggerBinder` in `logback-classic` 1.2.11, so it falls back to `NOPLogger`. The logunit `LogCapturer` tests then cast that logger to `ch.qos.logback.classic.Logger` and fail with the `ClassCastException`. Upgrading Logback to 1.4.x, which implements the SLF4J 2.x provider API, restores a real Logback logger. The SLF4J dependency stays at 2.0.3.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,6 +46,6 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.4.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```