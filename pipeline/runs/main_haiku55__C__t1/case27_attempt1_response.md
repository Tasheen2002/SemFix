The failure comes from mixing SLF4J versions. `slf4j-api` is now 2.0.6, but `logback-classic` is still 1.2.11, which only ships the SLF4J 1.x `StaticLoggerBinder`. SLF4J 2 ignores that binder and falls back to NOP, so `LoggerFactory.getLogger(...)` returns `NOPLogger`. The test's cast to logback's `Logger` then fails, and static initialization of the service tests breaks.

The fix is to move logback to 1.3.x, which implements the SLF4J 2 provider interface. I'm also pinning `logback-core` to the same version so the two artifacts stay aligned. This is a version bump only, with no test changes.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,11 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
+        </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```