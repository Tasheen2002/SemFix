The new slf4j-api 2.0.4 no longer binds to the old `logback-classic` 1.2.11, which targets slf4j 1.7.x. SLF4J therefore falls back to its NOP logger, and the tests that cast the logger to `ch.qos.logback.classic.Logger` fail. The fix is to move logback to 1.4.x, which supports slf4j 2.0 and keeps the logback implementation on the test classpath. The `logback-core` and `logback-classic` dependencies both use this property, so the change covers both.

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