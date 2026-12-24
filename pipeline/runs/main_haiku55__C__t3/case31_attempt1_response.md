The failure comes from a binding mismatch. slf4j-api 2.x no longer finds logback 1.2.x's `StaticLoggerBinder` (that class is for slf4j 1.7), so it falls back to the NOP logger. The test helper `logunit-logback` then casts that logger to the logback `Logger` class and throws the `ClassCastException`. The fix is to move logback to a 1.3.x release, which targets slf4j 2.x and still runs on Java 8. Both `logback-core` and `logback-classic` use the `${logback.version}` property, so one change updates both. The slf4j version stays at 2.0.4.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,5 +47,5 @@
 		<reporting>placeholder</reporting>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
```