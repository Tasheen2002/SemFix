The updated `slf4j-api` 2.0.3 is an SLF4J 2 API, but the test classpath still has `logback-classic` 1.2.11, which is an SLF4J 1 binding. SLF4J 2 ignores it, finds no provider, and falls back to `NOPLogger`. The tests that cast the logger to `ch.qos.logback.classic.Logger` then fail with the `ClassCastException`. The fix is to move the test logback artifacts to 1.3.4, which is an SLF4J 2 provider and still supports Java 8. Both `logback-core` and `logback-classic` use the `logback.version` property, so one change covers both.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -48,3 +48,3 @@
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.4</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
```