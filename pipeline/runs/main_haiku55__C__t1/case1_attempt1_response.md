The slf4j-api 2.0 line dropped the old `StaticLoggerBinder` discovery. The project still pins `logback-classic` 1.2.11, which only provides the 1.7-style binding, so SLF4J falls back to the NOP logger. LogUnit then casts that logger to Logback's `Logger` and throws `ClassCastException`. The fix is to move Logback to 1.4.x, which ships an SLF4J 2.x provider and still targets Java 8. Both `logback-core` and `logback-classic` use the `${logback.version}` property, so one change covers both.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,7 +46,7 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.4.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```