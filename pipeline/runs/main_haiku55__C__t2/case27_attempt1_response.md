The failure comes from `logback-classic` 1.2.11 on the classpath. It ships a legacy `org.slf4j.impl.StaticLoggerBinder`, which slf4j-api 2.x ignores, so SLF4J falls back to NOPLogger. Test code then casts that to a Logback `Logger`, which throws `ClassCastException` and breaks the static initializers. Logback 1.3.x is the line built for SLF4J 2.x, so I'm upgrading `logback-classic` to 1.3.5 and pinning `logback-core` to the same version so the two stay aligned. The slf4j dependency stays at 2.0.6.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,8 +150,13 @@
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