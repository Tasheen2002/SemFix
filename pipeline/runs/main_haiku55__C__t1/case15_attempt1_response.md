The failure is a binding mismatch. slf4j-api 2.0.5 no longer finds 1.7.x bindings, so it falls back to NOPLogger. The test then casts that logger to `ch.qos.logback.classic.Logger`, which fails. The fix is to move logback-classic to 1.3.x, the line built for SLF4J 2.x, and align logback-core with it. The test code still needs logback's `Logger` and `Appender` classes, so removing logback is not an option.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -170,7 +170,12 @@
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