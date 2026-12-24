SLF4J 2.x finds its backend through the `SLF4JServiceProvider` service interface. Logback 1.2.x only ships the old 1.7 `StaticLoggerBinder`, so SLF4J ignores it and falls back to a NOP logger. The logunit `LogCapturer` then casts that logger to Logback's `Logger` and fails with the `ClassCastException`. Upgrading Logback to 1.3.5, which targets SLF4J 2.x and still supports Java 8, restores a working provider. The `logback-core` and `logback-classic` dependencies both use the `${logback.version}` property, so one change covers both. The slf4j-api version stays at 2.0.5.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,5 +46,5 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
```