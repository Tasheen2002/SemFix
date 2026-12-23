The previous patch moved `logback-classic` to an SLF4J 2 provider but left `logback-core` at the 1.2.x version pulled in transitively by Dropwizard. The `NoSuchMethodError` on `EnvUtil.logbackVersion()` is the symptom of that mismatched pair. This patch moves `logback-classic` to 1.3.5 (the SLF4J 2 provider from the validated case) and declares `logback-core` at the same version so both come from one release line. The slf4j-api dependency stays at 2.0.1.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,8 +150,13 @@
         </dependency>
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
+        </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
             <artifactId>notifications-java-client</artifactId>
```