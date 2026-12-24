The slf4j-api 2.0.0 upgrade leaves no SLF4J 2 provider on the test classpath. The project's test logging uses logback 1.2.11, which only ships an SLF4J 1.x binding, so SLF4J falls back to `NOPLogger` and the logback casts fail. Upgrading the shared `logback.version` property to 1.3.4 moves both `logback-classic` and `logback-core` to an SLF4J 2 provider. This follows the validated companion-dependency fix from the knowledge base. The slf4j-api version stays at 2.0.0.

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