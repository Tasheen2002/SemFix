The NOP fallback happens because slf4j 2.x only discovers SLF4J-2 providers, and logback-classic 1.2.x is not one. The earlier patch moved logback-classic to 1.3.x but left logback-core on 1.2.11 transitively. The mismatched `EnvUtil.logbackVersion()` signature then caused the `NoSuchMethodError`. This patch upgrades logback-classic to 1.3.5 (the version validated in a past case with slf4j 2.0.1) and pins logback-core to the same version so the two modules match. The slf4j-api dependency stays at 2.0.1.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -205,10 +205,16 @@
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