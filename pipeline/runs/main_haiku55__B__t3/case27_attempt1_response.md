The updated `slf4j-api` 2.0.6 uses SLF4J 2.x provider discovery, which ignores the 1.7-era `logback-classic` 1.2.11 binding. With no provider found, `LoggerFactory` falls back to `NOPLogger`, so the test's `(Logger) LoggerFactory.getLogger(...)` cast fails. The fix upgrades `logback-classic` to 1.3.16, an SLF4J 2 provider, and leaves the slf4j-api version unchanged. This follows the validated companion-upgrade pattern from the knowledge base. The hunk line numbers are estimated from the pom excerpt, so the context lines are what should anchor the patch.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -179,5 +179,5 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.16</version>
         </dependency>
```