The 1.3.x `logback-classic` I added needs a matching `logback-core`. Dropwizard 2.1.4 pulls in `logback-core` 1.2.11 transitively, so the `NoSuchMethodError` on `EnvUtil.logbackVersion()` came from the mixed 1.2/1.3 pair. This patch moves `logback-classic` to 1.3.16, pins `logback-core` to the same version as a direct dependency so it overrides the transitive 1.2.11, and bumps `slf4j-api` to 2.0.17, the SLF4J release that 1.3.x logback is built against. Dependency versions only go up, so the rules are respected.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -58,7 +58,7 @@
         <dependency>
             <groupId>org.slf4j</groupId>
             <artifactId>slf4j-api</artifactId>
-            <version>2.0.6</version>
+            <version>2.0.17</version>
         </dependency>
         <dependency>
             <groupId>io.dropwizard</groupId>
@@ -150,7 +150,13 @@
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
```