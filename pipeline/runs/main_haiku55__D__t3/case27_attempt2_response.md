The SLF4J 2 binding was still mismatched: `NoSuchMethodError` on `Loader.systemClassloaderIfNull` means `logback-classic` and `logback-core` are on different versions. This patch moves `logback-classic` to 1.3.5, an SLF4J 2 provider that pairs with slf4j-api 2.0.6, and pins `logback-core` to the same version so Maven cannot resolve the older 1.2.x core transitively.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -137,7 +137,12 @@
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
```