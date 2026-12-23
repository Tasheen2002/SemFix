The failure comes from `slf4j-api` 2.x not finding a binding. The project still uses `logback-classic` 1.2.11, which targets SLF4J 1.7 and is ignored under SLF4J 2. SLF4J then falls back to `NOPLogger`, and the test's cast to `ch.qos.logback.classic.Logger` fails. The fix is to upgrade logback-classic to 1.3.5, an SLF4J 2 provider, as in the validated past case. The slf4j-api update stays in place.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```