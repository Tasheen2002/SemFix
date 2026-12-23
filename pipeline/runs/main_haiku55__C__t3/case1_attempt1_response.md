The slf4j-api 2.0.3 upgrade is incompatible with the test logging backend. `logback-classic` 1.2.11 targets SLF4J 1.7, so SLF4J 2.x ignores it and falls back to the NOP logger. LogUnit's `LogCapturer` then casts the logger to a Logback `Logger` and throws `ClassCastException`. Upgrading Logback to 1.4.x, which supports SLF4J 2.x and still runs on Java 8, provides a compatible binding. The dependency version stays unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,4 +47,4 @@
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.4.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
```