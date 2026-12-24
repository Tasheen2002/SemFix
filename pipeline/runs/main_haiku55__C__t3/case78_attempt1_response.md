The failure comes from `uk.org.lidalia:slf4j-test:1.2.0`. It supplies an SLF4J 1.7 `StaticLoggerBinder`, which slf4j-api 2.x ignores. With no provider, SLF4J falls back to a no-op logger, so the test's log capture finds no events. The fix is to swap in the SLF4J 2.x-compatible fork of the test logger, `com.github.valfirst:slf4j-test`, which keeps the `uk.org.lidalia.slf4jtest` package, so the test sources stay unchanged. I haven't compiled this, and the fork's exact version number is from memory.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -1,1 +1,1 @@
     <dependency>
-      <groupId>uk.org.lidalia</groupId>
+      <groupId>com.github.valfirst</groupId>
       <artifactId>slf4j-test</artifactId>
-      <version>1.2.0</version>
+      <version>3.0.0</version>
       <scope>test</scope>
     </dependency>
```