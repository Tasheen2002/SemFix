The failure comes from provider selection. slf4j-api 2.0.4 no longer binds to the SLF4J 1.x `StaticLoggerBinder` that logback-classic 1.2.11 provides. SLF4J ignores that binding and falls back to `NOPLogger`, so the tests' cast to `ch.qos.logback.classic.Logger` fails. The fix is a companion upgrade of logback-classic to 1.3.5, which is an SLF4J 2 provider and requires slf4j-api 2.x. It stays on Java 8, which this project targets.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -113,7 +113,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```