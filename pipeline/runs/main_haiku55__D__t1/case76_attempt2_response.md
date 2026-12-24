The failure is a provider mismatch. `slf4j-api` 2.0.2 is an SLF4J 2 API, but the only provider on the test classpath is `logback-classic` 1.2.11, which is an SLF4J 1.x binding. SLF4J 2 ignores it and falls back to `NOPLogger`, so the `(Logback Logger)` casts fail. Upgrading logback to 1.3.4, an SLF4J 2 provider, fixes this. The slf4j dependency stays at 2.0.2.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,7 +46,7 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.4</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
```