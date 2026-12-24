The failure is a provider mismatch. slf4j-api 2.0.x no longer binds to SLF4J 1.x providers, so it finds only `logback-classic` 1.2.11, which is an SLF4J 1.x binding and gets ignored. With no provider, SLF4J falls back to `NOPLogger`, and the tests that cast the logger to a logback class fail. The fix is to move logback to 1.3.x, which is an SLF4J 2 provider and still runs on Java 8. Both `logback-core` and `logback-classic` read `${logback.version}`, so changing that one property updates both.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,5 +47,5 @@
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.4</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```