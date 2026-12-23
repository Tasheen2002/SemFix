The build pulls `logback-classic` 1.2.11, which only binds to SLF4J 1.7. With `slf4j-api` 2.0.1, SLF4J finds no provider and falls back to `NOPLogger`. The tests then cast that logger to the Logback `Logger` type, which fails. The fix is to upgrade `logback-classic` to 1.3.5, an SLF4J 2 provider, and leave the `slf4j-api` upgrade in place. This matches the validated fix for the same SLF4J 2.0.1 breakage in the knowledge base.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -112,7 +112,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```