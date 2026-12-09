SLF4J 2.0 switched from `StaticLoggerBinder` (1.7.x bindings) to `ServiceLoader`-based `SLF4JServiceProvider` implementations, causing `slf4j-api` 2.0.3 to ignore `logback-classic` 1.2.11 and fall back to `NOPLogger`, which breaks `logunit-logback`'s cast to `ch.qos.logback.classic.Logger`. Updating `logback.version` in `pom.xml` from `1.2.11` to `1.3.4` upgrades `logback-core` and `logback-classic` to a Java 8-compatible SLF4J 2.0 provider.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -45,7 +45,7 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.4</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```