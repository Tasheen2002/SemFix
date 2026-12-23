The tests cast the SLF4J root logger to Logback's `Logger`. With slf4j-api 2.0.4 on the classpath, the 1.2.x `logback-classic` binding is ignored because it targets the 1.7 `StaticLoggerBinder` API. SLF4J falls back to `NOPLogger`, and the cast fails. The fix is to move `logback-classic` to 1.4.5, which uses the SLF4J 2.x provider API and still supports Java 8.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -120,7 +120,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.4.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```