The failure comes from the SLF4J 2 upgrade. `logback-classic` 1.2.11 is an SLF4J 1.x binding, so slf4j 2.0.6 ignores it ("Ignoring binding"), and `LoggerFactory` falls back to `NOPLogger`. The tests then cast that logger to logback's `Logger`, which throws the `ClassCastException`. The fix is to move the logback-classic version managed in `dependencyManagement` to 1.3.5, which is an SLF4J 2 provider and still works with Java 8 (the project's source level). The `slf4j-api` upgrade stays in place.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -110,7 +110,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```