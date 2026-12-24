The `slf4j-api` 2.0 line discovers logging backends through `SLF4JServiceProvider`, but `logback-classic` 1.2.11 only ships the 1.7-era `StaticLoggerBinder`. SLF4J therefore ignores the binding and falls back to `NOPLogger`. The test log capturer (`logunit-logback`) then casts that logger to a Logback `Logger`, which fails with the `ClassCastException`. The fix is to move Logback to 1.3.x, which implements the SLF4J 2.0 provider API and still targets Java 8. The `slf4j-api` version stays at 2.0.2.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,5 +47,5 @@
 	<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 	<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-	<logback.version>1.2.11</logback.version>
+	<logback.version>1.3.5</logback.version>
 	<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
```