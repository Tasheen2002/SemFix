The slf4j-api bump to 2.0.6 needs an SLF4J 2.x provider. The project still pulls in logback-classic 1.2.11, which only implements SLF4J 1.7. SLF4J 2 ignores that binding, so `LoggerFactory` falls back to `NOPLogger`, and the tests that cast it to `ch.qos.logback.classic.Logger` fail. The fix is to upgrade logback-classic to 1.3.16, an SLF4J 2 provider, and leave the slf4j-api version as it is.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -119,3 +119,3 @@
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.16</version>
         </dependency>
```