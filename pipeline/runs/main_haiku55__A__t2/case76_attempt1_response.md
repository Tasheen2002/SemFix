The new slf4j-api 2.0.x finds no provider because `logback-classic` 1.2.11 is an SLF4J 1.7 binding, so SLF4J falls back to `NOPLogger`. The test helpers (`LogCapturer`) then cast that logger to logback's `Logger` and fail with the `ClassCastException`. Upgrading logback to 1.3.5, which implements the SLF4J 2.0 API and still runs on Java 8, gives SLF4J a compatible provider. The slf4j-api version stays at 2.0.2.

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