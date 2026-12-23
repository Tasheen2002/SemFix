The failing tests show SLF4J 2.0.1 finding no provider and ignoring `logback-classic` 1.2.11, which is an SLF4J 1.7 binding. Logback 1.3.x is the SLF4J 2 provider, so I'm bumping `logback-classic` to 1.3.5, the version validated in the earlier case with slf4j-api 2.0.1. The `slf4j-api` dependency stays at 2.0.1, and this is a POM-only change. The previous patch failed to apply, so this one uses the exact `logback-classic` block from the shown pom.xml.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -167,9 +167,9 @@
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