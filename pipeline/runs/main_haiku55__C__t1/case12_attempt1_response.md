The `slf4j-api` 2.0.1 upgrade is not compatible with the `logback-classic` 1.2.11 binding. Logback 1.2.x targets SLF4J 1.7 and is ignored by SLF4J 2.x, so SLF4J falls back to the NOP logger. The test then casts that logger to `ch.qos.logback.classic.Logger`, which fails. The fix is to upgrade logback to a 1.3.x release, which targets SLF4J 2.x, and keep the SLF4J upgrade.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -170,7 +170,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```