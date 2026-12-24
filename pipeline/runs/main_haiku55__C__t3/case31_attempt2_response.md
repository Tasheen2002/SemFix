The failure comes from mixing SLF4J 2.x with a logback 1.2.x binding. logback 1.2.11 only implements the SLF4J 1.7 `StaticLoggerBinder` API, so SLF4J 2.0.4 ignores it and falls back to `NOPLogger`. The tests then cast that logger to logback's `Logger` for logunit, which throws the `ClassCastException`. The fix is to move logback to 1.3.x, which is the line that targets SLF4J 2.x and still runs on Java 8. The SLF4J dependency stays at 2.0.4.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,4 +47,4 @@
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
```