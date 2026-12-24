The breaking change is in slf4j 2.x provider selection. slf4j-api 2.0.4 only accepts SLF4J 2 providers, and the test classpath has `logback-classic` 1.2.11, which is an SLF4J 1.x binding. SLF4J ignores it and falls back to `NOPLogger`. The tests use LogUnit, which casts the logger to `ch.qos.logback.classic.Logger`, hence the `ClassCastException`.

The fix is to upgrade the test-scoped logback to 1.3.x, which is the SLF4J 2 provider line. The version is set through the existing `logback.version` property, which drives both `logback-core` and `logback-classic`. I chose 1.3.5 because it targets slf4j 2.0.4 and still supports the project's Java 1.8 target. The logback API that LogUnit uses is unchanged in 1.3.x.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -46,7 +46,7 @@
 		<project.resources.sourceEncoding>UTF-8</project.resources.sourceEncoding>
 		<project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.5</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
 	</properties>
 
```