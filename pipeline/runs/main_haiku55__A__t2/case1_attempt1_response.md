The `ClassCastException` comes from a binding mismatch. slf4j-api 2.0.3 can't use the logback-classic 1.2.11 binding, which was built for SLF4J 1.7.x. SLF4J ignores that binding and falls back to `NOPLogger`, and the test's `LogCapturer` then fails when it casts the logger to logback's `Logger`. The fix is to move logback to 1.3.x, which targets SLF4J 2.x and still runs on Java 8. The `logback.version` property drives both `logback-core` and `logback-classic`, so both move together.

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