The failure is a mixed logback classpath. Logback 1.2.x does not provide an SLF4J 2 binding, so SLF4J 2.0.1 falls back to NOP. Moving `logback-classic` to 1.3.5 (an SLF4J 2 provider) fixes the provider selection. But `logback-core` stays at 1.2.x via Dropwizard, which causes the `NoSuchMethodError` on `EnvUtil.logbackVersion()`. The fix is to upgrade `logback-classic` to 1.3.5 and pin `logback-core` to the same version so the two modules match. The slf4j-api dependency stays at 2.0.1.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -170,7 +170,13 @@
             <artifactId>googleauth</artifactId>
             <version>1.5.0</version>
         </dependency>
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.3.5</version>
+        </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
             <artifactId>notifications-java-client</artifactId>
```