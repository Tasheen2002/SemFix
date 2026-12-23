The `slf4j-api` 2.0.1 upgrade drops the SLF4J 1.7 binding discovery. The project's only logging provider, `logback-classic` 1.2.11, targets SLF4J 1.7, so SLF4J falls back to `NOPLogger`. The tests then cast that logger to `ch.qos.logback.classic.Logger`, which throws. Upgrading `logback-classic` to 1.3.5, an SLF4J 2 provider, restores a real logger and keeps the `slf4j-api` upgrade. This matches the validated fixes for the same breakage in other projects.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -139,7 +139,7 @@
         <dependency>
             <groupId>com.warrenstrange</groupId>
             <artifactId>googleauth</artifactId>
             <version>1.5.0</version>
         </dependency>
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```