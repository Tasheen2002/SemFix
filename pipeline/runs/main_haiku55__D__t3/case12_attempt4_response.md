The slf4j-api 2.0.1 upgrade leaves logback-classic 1.2.11 as the only binding on the classpath. Logback 1.2.x is an SLF4J 1.7 provider, so SLF4J 2 ignores it and falls back to `NOPLogger`. The tests then cast that logger to `ch.qos.logback.classic.Logger` and fail. I'm upgrading logback-classic to 1.3.5, an SLF4J 2 provider, and leaving slf4j-api at 2.0.1.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -140,7 +140,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```