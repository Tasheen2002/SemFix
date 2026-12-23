The SLF4J 2.0.3 API finds no provider on the classpath because `logback-classic` 1.2.11 is an SLF4J 1.x binding. SLF4J 2 ignores it and falls back to `NOPLogger`, which breaks the tests that cast the logger to `ch.qos.logback.classic.Logger`. The fix is to move the logback version property to 1.3.4, an SLF4J 2-compatible release that depends on slf4j-api 2.0.3. The `logback-core` and `logback-classic` dependencies both use `${logback.version}`, so one property change upgrades both.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,6 +46,6 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.4</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```