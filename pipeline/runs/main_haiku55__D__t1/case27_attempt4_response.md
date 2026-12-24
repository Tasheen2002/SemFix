The earlier patch likely changed only `logback-classic`. The new `NoSuchMethodError: EnvUtil.logbackVersion()` shows a mismatch: Dropwizard 2.1.4 still brings in a logback-core 1.2.x, which does not match the 1.3.x classic provider. This patch moves slf4j-api to 2.0.17 (still at or above the updated version), moves logback-classic to the SLF4J-2 provider 1.3.16, and pins logback-core to the same 1.3.16 so the two cannot diverge.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,11 +150,16 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.16</version>
         </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.3.16</version>
+        </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
             <artifactId>notifications-java-client</artifactId>
             <version>3.19.0-RELEASE</version>
         </dependency>
@@ -86,8 +86,8 @@
         <dependency>
             <groupId>org.slf4j</groupId>
             <artifactId>slf4j-api</artifactId>
-            <version>2.0.6</version>
+            <version>2.0.17</version>
         </dependency>
         <dependency>
             <groupId>io.dropwizard</groupId>
             <artifactId>dropwizard-auth</artifactId>
```