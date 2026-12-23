The failure comes from a binding mismatch. slf4j-api 2.0.x finds no provider because the classpath's `logback-classic` 1.2.11 only ships the 1.7-era `StaticLoggerBinder`. SLF4J falls back to `NOPLogger`, and the tests' cast of the root logger to `ch.qos.logback.classic.Logger` fails. Upgrading `logback-classic` to the 1.3.x line, which implements the SLF4J 2.0 `SLF4JServiceProvider` and still supports Java 8, restores a real Logback provider. The dependency stays at a version that works with slf4j 2.0.4, and the test code is unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -126,7 +126,7 @@
             <dependency>
                 <groupId>com.google.guava</groupId>
                 <artifactId>guava</artifactId>
                 <version>25.1-jre</version>
             </dependency>
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.8</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```