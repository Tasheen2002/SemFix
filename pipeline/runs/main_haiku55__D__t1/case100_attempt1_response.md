The failure happens because slf4j-api 2.0.0 uses the SLF4J 2 provider lookup. Logback 1.2.x only ships an SLF4J 1.x binding, so SLF4J falls back to `NOPLoggerFactory`, and `JadlerMockerTest` casts the result to logback's `LoggerContext`. The fix is to upgrade the test-scoped `logback-classic` to 1.3.5, which provides an SLF4J 2 binding. This matches the validated fix in the knowledge base. The dependency update itself stays unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
                 <scope>test</scope>
             </dependency>
             <dependency>
                 <groupId>junit</groupId>
```