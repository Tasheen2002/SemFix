The SLF4J 2 provider mismatch is the root cause: slf4j-api 2.0.5 needs an SLF4J 2 binding, and logback 1.2.x is not one. Moving logback-classic to 1.3.5, an SLF4J 2 provider validated in the knowledge base, fixes provider selection. My previous patch left `logback-core` at a 1.2.x version pulled in transitively through Dropwizard, which produced the `NoSuchMethodError` on `EnvUtil.logbackVersion()`. This patch declares `logback-core` explicitly at the same 1.3.5 version so the two modules match.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,12 @@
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
```