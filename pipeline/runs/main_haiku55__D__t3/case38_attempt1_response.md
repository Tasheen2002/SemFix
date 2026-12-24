The failure comes from the logback binding. `logback-classic` 1.2.11 is an SLF4J 1.x provider, so with slf4j-api 2.0.0 SLF4J ignores it and falls back to `NOPLogger`. The tests' `LogCapturer` expects a logback `Logger` and fails the cast. The fix is to move `logback-core` and `logback-classic` (both driven by the `logback.version` property) to 1.3.4, which is an SLF4J 2 provider and matches the validated fix in past case 1. The slf4j-api version stays at 2.0.0.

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