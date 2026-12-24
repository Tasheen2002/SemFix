The 2.0.4 `slf4j-api` no longer picks up the logback 1.2.x binding, which is an SLF4J 1.x provider. SLF4J 2 finds no provider, falls back to `NOPLogger`, and the tests that cast the logger to logback's `Logger` throw `ClassCastException`. The fix is to move the test logging backend to logback 1.3.x, which is an SLF4J 2 provider. Both `logback-core` and `logback-classic` read the `logback.version` property, so changing that one property upgrades both. The slf4j-api version stays at 2.0.4.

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