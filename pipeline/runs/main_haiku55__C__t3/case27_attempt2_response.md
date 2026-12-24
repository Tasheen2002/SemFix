The failure comes from a binding mismatch. slf4j-api 2.0.6 finds no provider because the only one on the classpath, logback-classic 1.2.11, targets SLF4J 1.7 and is ignored. SLF4J falls back to a NOP logger, and the test's cast to `ch.qos.logback.classic.Logger` fails. Upgrading logback-classic to 1.4.14, which implements the SLF4J 2.0 API, restores a working binding. Maven's nearest-wins resolution should also pull logback-core 1.4.14 in over the 1.2.11 that dropwizard-logging brings in transitively.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -160,7 +160,7 @@
             <artifactId>googleauth</artifactId>
             <version>1.5.0</version>
         </dependency>
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.4.14</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```