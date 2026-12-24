The breakage comes from mixing logback versions. The 1.3.x `logback-classic` I bumped to last time needs a matching `logback-core` 1.3.x, but Dropwizard pulls `logback-core` 1.2.11 transitively. Maven keeps that older core on the classpath, so `EnvUtil.logbackVersion()` is missing at runtime. The fix is to move `logback-classic` to the SLF4J-2-compatible 1.3.16 and pin `logback-core` to the same version explicitly, so both resolve to one release. This is a POM-only change and keeps `slf4j-api` at 2.0.6.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -96,9 +96,14 @@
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
             <artifactId>notifications-java-client</artifactId>
```