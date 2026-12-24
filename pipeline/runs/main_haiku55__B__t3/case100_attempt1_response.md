The `slf4j-api` 2.0.0 release discovers logging providers through `ServiceLoader` instead of the 1.x `StaticLoggerBinder`. The logback 1.2.11 on the test classpath only ships the old binding, so SLF4J ignores it and falls back to NOP. `JadlerMockerTest` then casts that NOP factory to `LoggerContext` and fails. The fix is to upgrade the test-scoped `logback-classic` to 1.3.5, which provides an SLF4J 2 provider. The test logback.xml files stay valid, and the dependency update is kept.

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