The breakage comes from pairing slf4j-api 2.x with the old logback-classic 1.2.11. Logback 1.2.x only provides the SLF4J 1.7 binding, so SLF4J 2.x ignores it and falls back to `NOPLogger`. The tests cast `LoggerFactory.getLogger(...)` to `ch.qos.logback.classic.Logger`, which fails. The fix is to upgrade logback-classic to 1.4.5, which targets SLF4J 2.x and still supports Java 8. The slf4j-api upgrade stays in place.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.4.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```