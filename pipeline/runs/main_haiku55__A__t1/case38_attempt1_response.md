The failure comes from the SLF4J 2.0 API. `logback-classic` 1.2.11 targets SLF4J 1.7 and is ignored at runtime ("Ignoring binding ... prior to 1.8"), so SLF4J falls back to `NOPLogger`. Code that casts the logger to `ch.qos.logback.classic.Logger` then throws `ClassCastException`. The fix is to upgrade the test-scoped logback to 1.3.x, which provides an SLF4J 2.0 binding and still supports Java 8 (the project's `java.version`). The slf4j-api dependency stays at 2.0.0.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,5 +46,5 @@
 		<resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
```