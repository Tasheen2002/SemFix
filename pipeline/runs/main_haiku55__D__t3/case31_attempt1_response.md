The breakage comes from the provider mismatch. slf4j-api 2.0.x only binds to SLF4J-2 providers, but the project still uses logback 1.2.11, which is an SLF4J-1 binding. SLF4J finds no provider, falls back to `NOPLogger`, and the test code's cast to logback's `Logger` fails. The fix keeps slf4j-api at 2.0.4 and moves logback-core and logback-classic to 1.3.16, which is an SLF4J-2 provider. Both artifacts use the `${logback.version}` property, so changing that one property upgrades both.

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
 	</properties>
```