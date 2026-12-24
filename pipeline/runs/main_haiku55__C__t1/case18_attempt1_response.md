The new `slf4j-api` 2.x does not recognize `logback-classic` 1.2.x, which only provides the 1.x `StaticLoggerBinder`. SLF4J falls back to its NOP logger, so the test's cast to `ch.qos.logback.classic.Logger` fails. Upgrading `logback-classic` to 1.4.x, which ships an SLF4J 2.x binding and still supports Java 8, fixes the binding. The `slf4j-api` version stays at 2.0.6.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -118,7 +118,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.4.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```