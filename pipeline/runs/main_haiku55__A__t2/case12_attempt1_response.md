The slf4j-api bump to 2.0.1 breaks the existing logback 1.2.11 binding. SLF4J 2.x discovers providers through `SLF4JServiceProvider` and ignores the old `StaticLoggerBinder` that logback 1.2.x ships, so SLF4J falls back to NOP. Tests then cast the NOP logger to `ch.qos.logback.classic.Logger` and fail. The fix is to upgrade logback-classic to a 1.4.x release that supports SLF4J 2.x, and to pin logback-core to the same version so the two modules stay aligned. The slf4j-api dependency stays at 2.0.1.

The hunk line numbers below are estimates because parts of the pom are omitted from the provided file. The hunk is anchored on the `logback-classic` block, so it should apply by content.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,12 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.4.1</version>
         </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.4.1</version>
+        </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
             <artifactId>notifications-java-client</artifactId>
```