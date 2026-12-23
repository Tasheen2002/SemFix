The `slf4j-api` 2.0.3 upgrade needs an SLF4J 2.x provider. The project's logback 1.2.11 binding is written for SLF4J 1.7 and is ignored (see the "Ignoring binding" message), so SLF4J falls back to `NOPLogger`. The `LogCapturer` helpers in the tests then cast that logger to logback's `Logger`, which fails. Upgrading logback to 1.3.x, which targets SLF4J 2.0 and still runs on Java 8, restores a working provider. The shared `logback.version` property covers both `logback-core` and `logback-classic`.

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