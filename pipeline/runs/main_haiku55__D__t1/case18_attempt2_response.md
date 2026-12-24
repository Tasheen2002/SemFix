The breakage comes from slf4j-api 2.x, which no longer detects the logback 1.2.x provider (it only supports SLF4J 1.7 bindings). SLF4J falls back to `NOPLogger`, and the tests cast it to `ch.qos.logback.classic.Logger`. The fix is to upgrade the managed logback-classic version to 1.3.5, an SLF4J 2 provider. The rest of the project is unchanged.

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