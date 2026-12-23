The previous patch moved only `logback-classic` to 1.3.16. Dropwizard's BOM manages `logback-core` at 1.2.11, so Maven resolved `logback-core` 1.2.11 under the 1.3.16 classic provider. That mismatch causes the `NoSuchMethodError` on `EnvUtil.logbackVersion()`, which also breaks the Stripe and other Dropwizard-based tests. The fix aligns both logback modules on 1.3.16, pins `logback-core` explicitly so the BOM cannot override it, and bumps `slf4j-api` to 2.0.17 to match the SLF4J 2 provider. The slf4j bump stays within the rule of keeping the dependency at 2.0.5 or higher.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -60,7 +60,7 @@
         <dependency>
             <groupId>org.slf4j</groupId>
             <artifactId>slf4j-api</artifactId>
-            <version>2.0.5</version>
+            <version>2.0.17</version>
         </dependency>
         <dependency>
             <groupId>io.dropwizard</groupId>
@@ -148,8 +148,13 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.16</version>
+        </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.3.16</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```