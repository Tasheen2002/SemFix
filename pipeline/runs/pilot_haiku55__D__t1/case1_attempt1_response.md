The failure comes from `slf4j-api` 2.0.3 finding no provider. Logback 1.2.x is an SLF4J 1.x binding, so SLF4J 2 ignores it and falls back to `NOPLogger`, which then fails the cast to `ch.qos.logback.classic.Logger`. Upgrading the logback version property to 1.3.4, an SLF4J 2 provider, fixes the provider selection. The `logback.version` property drives both `logback-core` and `logback-classic`, so this is a single-line POM change.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -48,3 +48,3 @@
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.4</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
```