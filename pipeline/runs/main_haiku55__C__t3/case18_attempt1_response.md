The `slf4j-api` 2.x line only discovers logging providers that implement the 2.x service-provider API. The project's `logback-classic` 1.2.11 is an SLF4J 1.7 binding (`StaticLoggerBinder`), so SLF4J ignores it and falls back to `NOPLogger`. The tests then cast `LoggerFactory.getLogger(ROOT)` to logback's `Logger`, which throws `ClassCastException`. The fix is to move `logback-classic` to 1.3.x, which targets SLF4J 2.x and still supports Java 8. The SLF4J version is unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,5 +150,5 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```