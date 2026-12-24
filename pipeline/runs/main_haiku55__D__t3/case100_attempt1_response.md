The breaking change is that slf4j-api 2.0.0 only accepts SLF4J 2.x providers. The project's logback-classic 1.2.11 is an SLF4J 1.x binding, so SLF4J falls back to a NOP logger, and the test's cast to `LoggerContext` fails. Upgrading logback-classic to 1.3.5, an SLF4J 2 provider that the knowledge base validated on this same project, restores a real `LoggerContext`. The slf4j-api version stays at 2.0.0.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -127,7 +127,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
                 <scope>test</scope>
             </dependency>
             <dependency>
```