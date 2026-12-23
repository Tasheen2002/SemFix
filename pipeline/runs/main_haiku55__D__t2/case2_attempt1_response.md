The failure is a provider mismatch. slf4j-api 2.0.4 only accepts SLF4J 2.x providers, but the classpath still has logback-classic 1.2.11, which is an SLF4J 1.x binding. SLF4J ignores it and falls back to `NOPLogger`, so the tests' cast to `ch.qos.logback.classic.Logger` fails. Upgrading logback-classic to 1.3.5, an SLF4J 2 provider that still supports Java 8, makes the provider load again. This is the companion-upgrade fix from the past cases. I haven't run the build, and the hunk line number is estimated from the excerpt.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -120,5 +120,5 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
             </dependency>
```