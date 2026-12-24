The cause is a binding mismatch. slf4j-api 2.0.x discovers providers through `META-INF/services`, not the 1.7-era `StaticLoggerBinder`. The test classpath still has logback-classic 1.2.11, which only ships the old binder, so SLF4J falls back to `NOPLogger`. The logunit capturers then cast that logger to logback's `Logger` and fail with the `ClassCastException`. The fix is to move the test logback modules to 1.3.5, which targets SLF4J 2.x and still runs on Java 8. The slf4j-api version stays at 2.0.5.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,5 +47,5 @@
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
```