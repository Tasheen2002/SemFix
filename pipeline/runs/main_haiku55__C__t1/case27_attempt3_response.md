The failure comes from mixing SLF4J 2.x with Logback 1.2.x. SLF4J 2.0 finds providers through `SLF4JServiceProvider` instead of the old `StaticLoggerBinder`, so it ignores `logback-classic` 1.2.11 and falls back to a NOP logger. The test then casts that logger to `ch.qos.logback.classic.Logger`, which fails. The fix is to move Logback to 1.3.x, which supports SLF4J 2. I'm also pinning `logback-core` to the same version so the two modules don't mismatch, which is the likely cause of the `NoSuchMethodError` seen in the previous attempt. I haven't run the build, and the hunk line numbers are estimated because parts of `pom.xml` were omitted from the listing.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -170,5 +170,10 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
+        <dependency>
+            <groupId>ch.qos.logback</groupId>
+            <artifactId>logback-core</artifactId>
+            <version>1.3.5</version>
+        </dependency>
```