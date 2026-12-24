The update to slf4j-api 2.0.5 dropped support for the 1.x binding API. The project's `logback-classic` 1.2.11 targets slf4j 1.7, so SLF4J ignores it and falls back to `NOPLogger`. The tests use logunit's `LogCapturer`, which casts the logger to a logback `Logger`, and that cast fails. The fix is to move logback to 1.3.x, which implements the slf4j 2.x provider API and still supports Java 8. Both `logback-core` and `logback-classic` share the `logback.version` property, so one change covers both.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -48,3 +48,3 @@
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
```