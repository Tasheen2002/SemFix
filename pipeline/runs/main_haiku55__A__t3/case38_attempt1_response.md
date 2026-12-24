The new `slf4j-api` 2.0.0 uses a `ServiceLoader`-based provider lookup instead of the old `StaticLoggerBinder`. The only binding on the classpath is `logback-classic` 1.2.11, which targets SLF4J 1.7, so SLF4J ignores it and falls back to `NOPLogger`. LogUnit's `LogCapturer` then casts that logger to `ch.qos.logback.classic.Logger` and fails. The fix is to upgrade logback to a 2.0-compatible release (1.4.x still runs on Java 8) by bumping the shared `logback.version` property, which covers both `logback-core` and `logback-classic`. The slf4j dependency stays at 2.0.0.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -39,7 +39,7 @@
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.4.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
```