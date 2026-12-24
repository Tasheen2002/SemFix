The failure comes from mixing SLF4J 2.x with a Logback 1.2.x binding. `slf4j-api` 2.0.2 no longer uses the old `StaticLoggerBinder` mechanism, and `logback-classic` 1.2.11 only provides that old binding. SLF4J ignores it and falls back to `NOPLogger`, so the test code's cast to Logback's `Logger` fails. Upgrading Logback to 1.3.x, which targets SLF4J 2.x, gives SLF4J a provider it can use. `logback-core` and `logback-classic` both use the `logback.version` property, so one change covers both.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,4 +47,4 @@
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
```