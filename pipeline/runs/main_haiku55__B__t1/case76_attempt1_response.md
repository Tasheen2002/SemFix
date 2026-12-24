The breakage comes from provider selection. SLF4J 2.x no longer accepts SLF4J 1.x bindings, so `logback-classic` 1.2.11 is ignored and `LoggerFactory` falls back to `NOPLogger`. Tests that cast the logger to a logback type then fail with `ClassCastException`. The fix is to move the test logback artifacts to 1.3.4, which is an SLF4J 2 provider and is compatible with slf4j-api 2.0.2. The `slf4j-api` dependency stays at 2.0.2.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,4 +47,4 @@
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.4</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
```