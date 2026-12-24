The failure comes from the SLF4J provider, not from the code. slf4j-api 2.0.2 is an SLF4J 2.x API, but the test classpath only has logback-classic 1.2.11, which is an SLF4J 1.x binding. SLF4J 2 ignores it ("Ignoring binding found ... StaticLoggerBinder"), so it falls back to `NOPLogger`, and the test code that casts the logger to `ch.qos.logback.classic.Logger` fails. The fix is to move the logback test providers to 1.3.x, which implements the SLF4J 2 provider interface. I bump the shared `logback.version` property, so both logback-core and logback-classic move together. The slf4j-api version stays at 2.0.2. This is the same companion upgrade validated in the first past case.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,4 +47,4 @@
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.4</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
```