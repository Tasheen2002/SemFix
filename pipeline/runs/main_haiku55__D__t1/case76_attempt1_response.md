The build now uses slf4j-api 2.0.2, which is an SLF4J 2 API. The only binding on the test classpath is `logback-classic` 1.2.11, which targets SLF4J 1.x. SLF4J ignores it, falls back to `NOPLogger`, and the tests' `LogCapturer` (logunit-logback) cast the logger to a Logback `Logger`, causing the `ClassCastException`. The fix is to move the test-scope Logback artifacts to 1.3.4, which provides an SLF4J 2 provider. Both `logback-core` and `logback-classic` use the `logback.version` property, so bumping that one property updates both. The slf4j-api dependency itself stays at 2.0.2.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,5 +47,5 @@
 		<reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.4</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
```