The failure happens because `slf4j-api` 2.0.2 finds no SLF4J 2 provider on the classpath. The only binding present is `logback-classic` 1.2.11, which targets SLF4J 1.x, so SLF4J falls back to `NOPLogger`. Tests that cast the logger to `ch.qos.logback.classic.Logger` then throw `ClassCastException`. The fix is to move logback to 1.3.x, which provides an SLF4J 2 binding. The `logback.version` property drives both `logback-core` and `logback-classic`, so changing it updates both. This follows the validated companion-upgrade approach from the knowledge base. The slf4j-api version stays at 2.0.2.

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