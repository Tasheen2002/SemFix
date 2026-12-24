The `slf4j-api` 2.x line only finds a provider when it sees an SLF4J 2 binding. The project still pins `logback-classic` and `logback-core` to 1.2.11, which is an SLF4J 1.x binding. SLF4J 2 ignores it and falls back to `NOPLogger`, so the test code that casts the logger to `ch.qos.logback.classic.Logger` fails. The fix is to move the shared `logback.version` property to 1.3.16, the SLF4J 2 provider line used in the validated past case. Both logback artifacts read that property, so they move together. Logback 1.3.x still targets Java 8, which matches `java.version` 1.8.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,5 +46,5 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.16</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
```