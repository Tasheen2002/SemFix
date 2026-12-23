The failure is a classpath mismatch. The project's `logback-classic` is 1.2.11, which the SLF4J 2 provider check ignores, so SLF4J falls back to NOP. My earlier fix pinned only `logback-classic` to a 1.3.x release, which left `logback-core` at a different version. The resulting `NoSuchMethodError` on `EnvUtil.logbackVersion()` shows the two logback jars are out of step. This patch moves `logback-classic` to 1.3.16, pins `logback-core` to the same version so it cannot resolve back to 1.2.x, and raises `slf4j-api` to 2.0.17, which is the SLF4J 2 release that pairs with logback 1.3.16. Keeping `slf4j-api` at 2.0.17 or higher satisfies the update rule.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -92,7 +92,7 @@
         <dependency>
             <groupId>org.slf4j</groupId>
             <artifactId>slf4j-api</artifactId>
-            <version>2.0.1</version>
+            <version>2.0.17</version>
         </dependency>
         <dependency>
             <groupId>io.dropwizard</groupId>
@@ -180,8 +180,13 @@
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