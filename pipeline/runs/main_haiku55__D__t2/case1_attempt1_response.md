The `slf4j-api` 2.x line no longer finds the test-scoped `logback-classic 1.2.11`, because that binding targets SLF4J 1.x. SLF4J 2 therefore falls back to `NOPLogger`, and logunit's cast to `ch.qos.logback.classic.Logger` fails. The fix is to move the logback test dependencies to 1.3.4, which is an SLF4J 2 provider. Both `logback-core` and `logback-classic` read `${logback.version}`, so one property change covers both. This matches the validated companion upgrade in past case 2.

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