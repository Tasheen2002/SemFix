The new slf4j-api 2.0.2 finds no provider on the classpath because the only binding, `logback-classic` 1.2.11, targets SLF4J 1.7.x. SLF4J falls back to the NOP logger, and `logunit-logback` then casts that logger to a Logback `Logger`, which throws the `ClassCastException`. The fix is to upgrade Logback to the 1.3.x line, which implements the SLF4J 2.0 API and still runs on Java 8. Since the Logback artifacts are already test-scoped and use `${logback.version}`, changing that one property updates both `logback-core` and `logback-classic`.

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