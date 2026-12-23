The new `slf4j-api` 2.0.1 can't use the `logback-classic` 1.2.11 binding, because that binding targets SLF4J 1.7 (`StaticLoggerBinder`). SLF4J 2.x finds no provider, falls back to `NOPLogger`, and `EventMessageHandlerTest` then casts that to a Logback `Logger`, which fails. The fix is to upgrade Logback to 1.3.5, the release line that supports SLF4J 2.x and still runs on Java 8. I also pin `logback-core` to the same version so Maven's nearest-wins resolution doesn't leave a mismatched 1.2.11 core on the classpath. The `slf4j-api` 2.0.1 declaration is unchanged.

I couldn't see the exact line numbers in the omitted part of the pom, so the hunk header's line offset is an estimate. The context lines match the declaration as shown.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -143,7 +143,12 @@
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