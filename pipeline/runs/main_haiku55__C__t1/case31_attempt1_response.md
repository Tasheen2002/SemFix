The dependency bump to slf4j-api 2.0.4 leaves no usable SLF4J provider on the classpath. The project's logback-classic 1.2.11 is an SLF4J 1.7 binding, so SLF4J 2.x ignores it and falls back to a NOP logger. Tests that cast `LoggerFactory.getLogger(...)` to `ch.qos.logback.classic.Logger` then fail with the `ClassCastException`. The fix is to upgrade logback to the 1.3.x line, which targets SLF4J 2 and still supports Java 8, the project's target. Both `logback-core` and `logback-classic` use the `${logback.version}` property, so one change covers both.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -20,7 +20,7 @@
 	<properties>
 		<java.version>1.8</java.version>
 		<git.repo.host>github.com</git.repo.host>
 		<git.repo.path>retest/${project.artifactId}</git.repo.path>
 		<project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
```