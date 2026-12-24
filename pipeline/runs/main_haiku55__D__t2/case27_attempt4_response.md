The previous patch moved `logback-classic` to 1.3.x but left `logback-core` at 1.2.x, which Dropwizard pulls in transitively. That mismatch causes the `NoSuchMethodError` on `EnvUtil.logbackVersion()`. This patch upgrades `slf4j-api` to 2.0.17 (still above 2.0.6), moves `logback-classic` to the SLF4J-2 provider 1.3.16, and declares `logback-core` at the matching 1.3.16 so the two logback artifacts stay in sync.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -61,5 +61,5 @@
         <dependency>
             <groupId>org.slf4j</groupId>
             <artifactId>slf4j-api</artifactId>
-            <version>2.0.6</version>
+            <version>2.0.17</version>
         </dependency>
@@ -117,5 +117,10 @@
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
```