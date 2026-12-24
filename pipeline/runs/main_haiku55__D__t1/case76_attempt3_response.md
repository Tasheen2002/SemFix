The failure comes from the logback binding. `slf4j-api` 2.0.2 no longer accepts SLF4J 1.x providers, so it falls back to NOP and `logback-classic` 1.2.11 (an SLF4J 1.x binding) is ignored. The fix is to upgrade logback to 1.3.4, which provides an SLF4J 2 binding. It still runs on Java 8, and the knowledge base validated this pairing. The change is one line in the `logback.version` property.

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