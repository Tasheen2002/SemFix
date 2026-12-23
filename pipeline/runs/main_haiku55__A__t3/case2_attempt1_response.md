The tests cast the root SLF4J logger to Logback's `Logger`. slf4j-api 2.x discovers providers through `SLF4JServiceProvider` and ignores the 1.7-style `StaticLoggerBinder` in logback-classic 1.2.11, so it falls back to `NOPLogger` and the cast fails. Upgrading logback-classic to 1.4.5, which is built for slf4j 2.0 and still runs on Java 8, restores a provider that returns a real Logback `Logger`.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -125,7 +125,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.4.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```