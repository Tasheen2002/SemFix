The failure comes from logback-classic 1.2.11, which is an SLF4J 1.x provider. SLF4J 2.0.0 ignores it because it looks for `org.slf4j.spi.SLF4JServiceProvider` instead of `StaticLoggerBinder`, so it falls back to NOP loggers and the tests' `(logback) LoggerFactory.getLogger(...)` casts fail. Moving the shared `logback.version` property to 1.3.4 selects an SLF4J 2 provider for logback-core and logback-classic. It stays on Java 8 (the project targets 1.8), and the slf4j-api version is unchanged.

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