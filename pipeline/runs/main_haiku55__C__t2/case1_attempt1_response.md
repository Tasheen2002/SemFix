The failure comes from logback 1.2.x. Its `logback-classic` jar ships the SLF4J 1.7 `StaticLoggerBinder`, which slf4j-api 2.0.x ignores, so SLF4J falls back to NOP. The logunit `LogCapturer` then casts the NOP logger to a logback `Logger` and throws `ClassCastException`. The fix is to move logback to 1.3.x, which implements the SLF4J 2.0 provider API. I'm keeping slf4j-api at 2.0.3 and not touching the tests.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,4 +47,4 @@
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
```