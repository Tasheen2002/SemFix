The dependency update moved `slf4j-api` to 2.0.6, but the project still pulls in `logback-classic` 1.2.11. That Logback release only ships the SLF4J 1.x `StaticLoggerBinder`, which SLF4J 2 ignores, so `LoggerFactory` falls back to `NOPLogger`. The test then casts that to `ch.qos.logback.classic.Logger` and fails. The fix is to bump `logback-classic` to 1.3.16, a release that uses the SLF4J 2 provider interface. The `slf4j-api` version stays at 2.0.6.

I could not see the exact line numbers in `pom.xml`, so the hunk header is approximate. The context lines come from the file as shown.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -200,7 +200,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.16</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```