The failure comes from `logback-classic` 1.2.11, which is an SLF4J 1.x provider. With `slf4j-api` 2.0.6 it is ignored, so `LoggerFactory` falls back to `NOPLogger`, and the tests' cast to `ch.qos.logback.classic.Logger` fails. The fix is a companion upgrade to `logback-classic` 1.3.5, an SLF4J 2 provider that still supports Java 8, which this project targets. The `slf4j-api` version stays at 2.0.6.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -120,7 +120,7 @@
             <dependency>
                 <groupId>com.google.guava</groupId>
                 <artifactId>guava</artifactId>
                 <version>25.1-jre</version>
             </dependency>
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
                 <artifactId>slf4j-api</artifactId>
                 <version>2.0.6</version>
             </dependency>
```