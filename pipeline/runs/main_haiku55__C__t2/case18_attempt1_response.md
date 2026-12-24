The failure comes from a provider mismatch. slf4j-api 2.0.x discovers logging backends through `SLF4JServiceProvider` and ignores the 1.x `StaticLoggerBinder`. The project's `logback-classic` 1.2.11 only ships the 1.x binder, so SLF4J falls back to `NOPLogger`. The tests then cast that logger to logback's `Logger` and fail. The fix is to upgrade `logback-classic` to 1.3.5, the 1.3.x line that targets SLF4J 2.0 while still supporting Java 8 (the project's source level). The dependency version is managed in `dependencyManagement`, so only that version needs changing.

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
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```