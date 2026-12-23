The logback-classic 1.2.11 on the classpath is a binding for the SLF4J 1.7 API. SLF4J 2.0 ignores it and falls back to NOP, so `LoggerFactory.getLogger(...)` returns `NOPLogger`, and the test's cast to `ch.qos.logback.classic.Logger` fails. The fix is to move logback to 1.3.x, which targets SLF4J 2.0 and provides a compatible provider. I also declare `logback-core` at the same version so Maven doesn't mix core 1.2.x with classic 1.3.x. SLF4J stays at 2.0.1 because the direct declaration wins.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,12 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.14</version>
         </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.3.14</version>
+        </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```