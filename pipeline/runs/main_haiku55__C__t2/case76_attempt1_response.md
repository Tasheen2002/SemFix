The failure comes from a binding mismatch. slf4j-api 2.0.2 finds no provider on the classpath because `logback-classic` 1.2.11 only ships the SLF4J 1.7 `StaticLoggerBinder`, so SLF4J falls back to `NOPLogger`. The logunit `LogCapturer` then casts that logger to logback's `Logger` and fails. Logback 1.3.x supports the SLF4J 2.x `SLF4JServiceProvider` API and still targets Java 8, so I'm bumping `logback.version` to 1.3.5. That keeps slf4j-api at 2.0.2 and doesn't touch the tests.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -48,5 +48,5 @@
 		<reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
```