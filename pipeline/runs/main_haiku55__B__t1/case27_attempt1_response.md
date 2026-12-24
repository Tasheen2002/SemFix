The `slf4j-api` 2.0.6 jar no longer binds to the SLF4J 1.7 provider. The project still has `logback-classic` 1.2.11, which only ships a 1.7-style `StaticLoggerBinder`, so SLF4J falls back to `NOPLogger`. The test then casts that to logback's `Logger` and fails. The fix is to upgrade `logback-classic` to 1.3.5, an SLF4J 2 provider that is compatible with slf4j-api 2.0.x. The dependency stays at 2.0.6. I chose 1.3.5 over 1.3.16 because 1.3.16 is built against a newer SLF4J 2.0.x and could hit missing methods with the pinned 2.0.6. The hunk line numbers are estimated from the partial pom, so the context lines are what should match.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -130,5 +130,5 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
```