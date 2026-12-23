The failure comes from `slf4j-api` 2.x not finding a compatible binding. The project's `logback-classic` 1.2.11 is an SLF4J 1.x provider, so SLF4J 2 ignores it and falls back to `NOPLogger`. Tests that cast the logger to a Logback type then throw `ClassCastException`. The fix is to move `logback.version` to 1.3.4, an SLF4J 2-compatible release. `logback-core` and `logback-classic` both use this property, so one change covers both. The slf4j-api update stays as it is.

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