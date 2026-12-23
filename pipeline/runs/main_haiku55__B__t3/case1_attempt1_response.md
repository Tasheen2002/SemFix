The `NOPLogger` fallback happens because slf4j-api 2.0.3 no longer accepts the SLF4J 1.x binding in `logback-classic` 1.2.11. SLF4J 2 ignores that binding, finds no provider, and falls back to a no-op logger. Tests that cast the logger to `ch.qos.logback.classic.Logger` then fail with a `ClassCastException`. Upgrading logback to 1.3.4, an SLF4J 2 provider, restores a real provider. The `logback.version` property drives both `logback-core` and `logback-classic`, so one change updates both. The slf4j-api upgrade is kept.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,7 +46,7 @@
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.4</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
```