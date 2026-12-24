The `slf4j-api` 2.0.6 upgrade drops the old 1.7 provider lookup, so SLF4J finds no provider and falls back to `NOPLogger`. The tests then cast that logger to logback's `Logger`, which fails. The logback-classic 1.2.11 binding targets SLF4J 1.7 and is ignored. The fix is to upgrade logback-classic to 1.3.5, an SLF4J 2 provider, in `dependencyManagement`. The `provided`-scope dependency inherits the managed version, so the test classpath picks it up.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -115,7 +115,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```