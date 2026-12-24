The failure comes from `logback-classic` 1.2.11. That line targets SLF4J 1.7 and is ignored under slf4j-api 2.x, so SLF4J falls back to `NOPLogger`, and logunit's `LogCapturer` then fails casting it to `ch.qos.logback.classic.Logger`. Upgrading logback to 1.3.x, which supports SLF4J 2.x and still targets Java 8, makes the logback binding load again. The fix is a one-line change to the `logback.version` property in `pom.xml`.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -48,3 +48,3 @@
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
```