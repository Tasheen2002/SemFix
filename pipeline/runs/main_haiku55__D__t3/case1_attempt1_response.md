The failure comes from a provider mismatch. slf4j-api 2.0.3 only binds to SLF4J 2.x providers, but the test classpath still has logback-classic 1.2.11, which is an SLF4J 1.x binding. SLF4J therefore falls back to `NOPLogger`, and logunit's `LogCapturer` fails when it casts that to a logback `Logger`. The fix is to move the test logging backend to logback 1.3.4, which is the SLF4J 2 provider line and matches slf4j-api 2.0.3. The `logback.version` property drives both logback-core and logback-classic, so changing it upgrades both together. The slf4j-api dependency itself is unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,7 +46,7 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.4</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```