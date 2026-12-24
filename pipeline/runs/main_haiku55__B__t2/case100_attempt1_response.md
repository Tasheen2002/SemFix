The slf4j-api 2.0.0 upgrade drops support for SLF4J 1.x bindings. The project's test provider, `logback-classic` 1.2.11, is an SLF4J 1.7 binding, so SLF4J reports "Ignoring binding" and falls back to `NOPLoggerFactory`. The test then casts that factory to `LoggerContext` and fails. Upgrading `logback-classic` in the parent POM's dependencyManagement to 1.3.5, an SLF4J 2 provider, restores a real logging backend. The dependency is managed centrally, so no child module changes are needed.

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