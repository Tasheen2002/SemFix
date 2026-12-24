The dependency update moved `slf4j-api` to 2.x, but the only SLF4J binding on the test classpath is `logback-classic` 1.2.11, which targets SLF4J 1.x. SLF4J 2 ignores it, so `LoggerFactory` falls back to `NOPLogger`, and the tests that cast loggers to Logback's `Logger` fail with `ClassCastException`. The fix is to move Logback to the 1.3.x line, which provides an SLF4J 2 binding. The `logback.version` property drives both `logback-core` and `logback-classic`, so bumping it to 1.3.16 keeps them in step. This matches the validated companion upgrade in the knowledge base.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,7 +46,7 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.16</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```