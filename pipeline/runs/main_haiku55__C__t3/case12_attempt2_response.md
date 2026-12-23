The slf4j-api 2.0.1 upgrade leaves `logback-classic 1.2.11` on the classpath. That binding targets slf4j 1.7 and is ignored, so slf4j falls back to NOP. The test then casts the NOP logger to a logback `Logger` and fails. The previous attempt only bumped `logback-classic`, which left `logback-core` at the older transitive version and caused the `NoSuchMethodError` on `EnvUtil.logbackVersion()`. This patch moves both `logback-classic` and `logback-core` to 1.4.5, which provides an slf4j 2.x binding and matching core classes. The slf4j dependency stays at 2.0.1.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -158,7 +158,12 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.4.5</version>
         </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.4.5</version>
+        </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```