The breakage comes from the logging provider, not from the code. slf4j-api 2.0.0 only binds to SLF4J 2.x providers, and the project's only provider is `logback-classic` 1.2.11, which is an SLF4J 1.x binding. SLF4J therefore falls back to `NOPLogger`, and the tests that cast `LoggerFactory.getLogger(...)` to a logback `Logger` fail with the `ClassCastException`.

The fix is to move the test logging backend to logback 1.3.x, which targets SLF4J 2. The `logback.version` property drives both `logback-core` and `logback-classic`, so changing that one property upgrades both. The project targets Java 8, which logback 1.3.x supports. The `slf4j-api` version stays at 2.0.0.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,5 +46,5 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.4</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```