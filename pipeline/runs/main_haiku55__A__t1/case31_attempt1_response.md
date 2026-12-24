The updated `slf4j-api` 2.0.4 finds no provider on the classpath. The only binding present is `logback-classic` 1.2.11, which targets SLF4J 1.7 (`StaticLoggerBinder`) and is ignored. SLF4J falls back to `NOPLogger`, and logunit's cast to `ch.qos.logback.classic.Logger` fails. The fix is to move the logback test dependencies to 1.3.x, which implements the SLF4J 2.0 `SLF4JServiceProvider` and still supports Java 8, the project's target. Both logback artifacts share the `logback.version` property, so bumping it keeps them in sync.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,6 +46,6 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
```