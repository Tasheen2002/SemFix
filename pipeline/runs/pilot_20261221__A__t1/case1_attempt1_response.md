SLF4J 2.0.x uses the `ServiceLoader`-based provider mechanism (`SLF4JServiceProvider`) and ignores legacy 1.7.x `StaticLoggerBinder` bindings, causing Logback `1.2.11` to be skipped and SLF4J to fall back to `NOPLogger` (which breaks `logunit-logback` with a `ClassCastException`). Updating the `logback.version` property in `pom.xml` from `1.2.11` to `1.3.4` (the Java 8-compatible Logback release series supporting SLF4J 2.0.x) provides the required SLF4J 2.0 service provider for Logback.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -32,7 +32,7 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.4</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```