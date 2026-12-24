The breakage comes from SLF4J 2.x provider discovery. slf4j-api 2.0.6 ignores the SLF4J 1.x binding in `logback-classic:1.2.11`, so `LoggerFactory` falls back to `NOPLogger`. The tests then cast that to `ch.qos.logback.classic.Logger` and fail. Upgrading logback-classic to 1.3.5, an SLF4J 2 provider that still supports Java 8 (the project compiles at source 1.8), restores a Logback logger. This matches the validated fix from the knowledge base. The slf4j-api upgrade stays in place.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -118,7 +118,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```