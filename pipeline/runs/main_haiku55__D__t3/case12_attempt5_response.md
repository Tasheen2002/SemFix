The slf4j 2.x upgrade moves provider discovery to the SLF4J 2 `SLF4JServiceProvider` mechanism, so the old logback 1.2.x binding is ignored and the logger falls back to NOP. The previous attempt moved only `logback-classic` forward. That left `logback-core` at 1.2.x, which is why `EnvUtil.logbackVersion()` now fails with `NoSuchMethodError`. This patch moves `logback-classic` to the SLF4J-2-compatible 1.3.5 (the version validated in the knowledge base) and declares `logback-core` explicitly at the same version. The explicit declaration keeps Maven from resolving a 1.2.x core transitively through `pay-java-commons` or dropwizard. The slf4j-api dependency stays at 2.0.1.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -170,5 +170,10 @@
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
```