The `slf4j-api` bump to 2.0.6 means SLF4J 2 no longer accepts `logback-classic` 1.2.11 as a provider, since it still ships the SLF4J 1.x `StaticLoggerBinder`. SLF4J falls back to `NOPLogger`, and the test code's cast to `ch.qos.logback.classic.Logger` fails. Upgrading `logback-classic` to 1.3.5, an SLF4J 2 provider that works with `slf4j-api` 2.0.6, restores a real logger. The dependency update itself stays in place. The hunk's line numbers are estimated from the omitted pom excerpt, so the hunk may apply with an offset.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -118,7 +118,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```