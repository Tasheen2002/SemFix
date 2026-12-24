The failure comes from the SLF4J 2 provider mismatch. `slf4j-api` 2.0.4 finds no provider, because the only binding on the classpath is `logback-classic` 1.2.11, which targets SLF4J 1.x. SLF4J falls back to `NOPLogger`, and the code that casts the logger to `ch.qos.logback.classic.Logger` fails. The fix is to move logback to 1.3.x, which ships an SLF4J 2 provider. Both `logback-core` and `logback-classic` use the `logback.version` property, so one change covers both. I kept `slf4j-api` at 2.0.4 and did not touch the dependency update itself.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -47,5 +47,5 @@
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.16</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 
```