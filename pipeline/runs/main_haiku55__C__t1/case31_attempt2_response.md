The tests fail because SLF4J 2.x no longer discovers logback 1.2.x. That binding is built for SLF4J 1.7 (`StaticLoggerBinder`), so SLF4J falls back to the NOP logger, and `LogCapturer` cannot cast it to `ch.qos.logback.classic.Logger`. Upgrading logback to 1.3.x, which targets SLF4J 2.x and still runs on Java 8, restores a provider that the test logging setup can use. The dependency stays at 2.0.4.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,6 +47,6 @@
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```