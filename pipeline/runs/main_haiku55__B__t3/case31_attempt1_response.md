The dependency update moved `slf4j-api` to 2.0.4, which only discovers SLF4J 2.x providers. The project still pulls in logback 1.2.11, which is an SLF4J 1.x binding, so SLF4J falls back to `NOPLogger`. LogCapturer then casts that logger to logback's `Logger` and fails. The fix is to bump the logback version property to 1.3.16, an SLF4J 2 provider, which updates both `logback-core` and `logback-classic`. The slf4j-api version stays at 2.0.4.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,6 +46,6 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.16</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```