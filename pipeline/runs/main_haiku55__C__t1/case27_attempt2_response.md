The slf4j-api upgrade to 2.0.6 left logback-classic at 1.2.11, which only ships an SLF4J 1.7 binding (`StaticLoggerBinder`). SLF4J 2.x ignores that binding, so it falls back to the NOP logger, and logback's `LoggerFactory` cast fails. Upgrading logback-classic to 1.3.5, which implements the SLF4J 2.x service provider and works on Java 8+, lets logging bind correctly. The slf4j-api version stays at 2.0.6.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -180,5 +180,5 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
```