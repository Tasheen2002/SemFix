The slf4j-api 2.0 API no longer accepts the SLF4J 1.x binding that the project pulls in through `logback-classic` 1.2.11. SLF4J 2 ignores that binding and falls back to the NOP logger, so the tests' `(Logger) LoggerFactory.getLogger(...)` casts fail. Upgrading the logback property to 1.3.4 supplies an SLF4J 2 provider. That line is shared by `logback-core` and `logback-classic`, and 1.3.4 still runs on Java 8.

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