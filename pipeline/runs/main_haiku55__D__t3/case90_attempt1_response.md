The dependency update moved `slf4j-api` to 2.0.x, which only recognizes SLF4J 2 providers. The project's `logback-classic` 1.2.11 is an SLF4J 1.x binding, so it is ignored and SLF4J falls back to `NOPLogger`. The tests then cast that logger to `ch.qos.logback.classic.Logger` and fail. The fix is to upgrade the logback version property to 1.3.16, which provides SLF4J 2 support. Logback 1.3.x still targets Java 8, so the project's `java.version` stays valid. The `slf4j-api` version is unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -48,3 +48,3 @@
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.16</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
```