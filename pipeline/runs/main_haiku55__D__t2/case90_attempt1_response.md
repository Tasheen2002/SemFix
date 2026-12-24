The SLF4J 2.x API no longer detects the logback 1.2.x binding, which only ships the SLF4J 1.x `StaticLoggerBinder`. SLF4J falls back to `NOPLogger`, and the tests' cast to `ch.qos.logback.classic.Logger` fails. The fix is to move logback to 1.3.16, which provides an SLF4J 2 service provider, and to bump slf4j-api to 2.0.17, which matches what logback 1.3.16 expects. This mirrors the validated companion-upgrade fix from the knowledge base.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -48,3 +48,3 @@
 		<maven.surefire.and.failsafe.version>3.0.0-M6</maven.surefire.and.failsafe.version>
-		<logback.version>1.2.11</logback.version>
+		<logback.version>1.3.16</logback.version>
 		<eclipse.persistence.version>2.5.2</eclipse.persistence.version>
@@ -76,5 +76,5 @@
 		<dependency>
 			<groupId>org.slf4j</groupId>
 			<artifactId>slf4j-api</artifactId>
-			<version>2.0.5</version>
+			<version>2.0.17</version>
 		</dependency>
```