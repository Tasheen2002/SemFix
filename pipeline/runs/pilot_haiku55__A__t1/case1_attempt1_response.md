The `slf4j-api` 2.0.x upgrade means SLF4J 2.x can't find a provider on the classpath. The only binding present is `logback-classic` 1.2.11, which targets SLF4J 1.7 and is ignored. SLF4J falls back to `NOPLogger`, and the code that casts `LoggerFactory.getLogger(...)` to `ch.qos.logback.classic.Logger` fails. The fix is to upgrade logback to the 1.3.x line, which is built for SLF4J 2.x and still runs on Java 8. The `logback.version` property drives both the `logback-core` and `logback-classic` test dependencies.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,4 +47,4 @@
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
```