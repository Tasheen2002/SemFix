The slf4j-api 2.0.x line no longer binds to logback 1.2.x, which is an SLF4J 1.7 provider. SLF4J 2 finds no provider, falls back to `NOPLogger`, and the test's cast to `ch.qos.logback.classic.Logger` fails. Upgrading `logback-classic` to 1.3.5, an SLF4J 2 provider, fixes the binding. Keeping slf4j-api at 2.0.5 satisfies the update rule, and logback-core resolves to 1.3.5 through the direct logback-classic dependency.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -250,7 +250,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```