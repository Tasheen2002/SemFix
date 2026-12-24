The failure comes from SLF4J 2.x provider discovery. SLF4J 2 only binds to providers that implement its `SLF4JServiceProvider` interface. The `logback-classic` 1.2.11 jar on the classpath only has the legacy `StaticLoggerBinder`, so SLF4J falls back to the NOP logger. The tests then cast that NOP logger to logback's `Logger`, which throws the `ClassCastException`. The fix is to upgrade `logback-classic` to 1.3.x, which provides the SLF4J 2 provider and still supports Java 8. Logback stays in `provided` scope, so the tests keep their logger on the test classpath.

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
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```