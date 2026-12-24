The failure comes from a binding mismatch. slf4j-api 2.0.4 finds no provider because the test classpath's logback-classic 1.2.11 only ships the SLF4J 1.7 `StaticLoggerBinder`. slf4j 2.x ignores that binding and falls back to `NOPLogger`, so logunit's `LogCapturer` cannot cast the logger to `ch.qos.logback.classic.Logger`. The fix is to move logback to 1.3.x, which provides the SLF4J 2.x `SLF4JServiceProvider` and still runs on Java 8.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,7 +46,7 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```