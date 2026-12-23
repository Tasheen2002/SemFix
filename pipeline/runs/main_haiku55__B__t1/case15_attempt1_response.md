The `slf4j-api` 2.0.5 upgrade no longer accepts the SLF4J 1.7 binding. The old `logback-classic` 1.2.11 provides a `StaticLoggerBinder`, which SLF4J 2 ignores, so SLF4J falls back to `NOPLogger`. Tests that cast `LoggerFactory.getLogger(...)` to `ch.qos.logback.classic.Logger` then fail with a `ClassCastException`. The fix is to upgrade logback-classic to 1.3.x, which ships an SLF4J 2 provider. That follows the validated companion-upgrade pattern from the knowledge base. The slf4j-api version stays at 2.0.5. Logback-core is pulled in transitively at the same 1.3.x line because the nearest declaration wins.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -226,7 +226,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```