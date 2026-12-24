The failure comes from the test dependency, not the test code. `uk.org.lidalia:slf4j-test:1.2.0` ships an SLF4J 1.x `StaticLoggerBinder`, which SLF4J 2.x ignores. The API then falls back to the NOP logger, so `TestLoggerFactory` captures nothing and the assertions fail. The fix is to swap in a SLF4J 2-compatible fork of slf4j-test, `com.github.valfirst:slf4j-test`, which keeps the `uk.org.lidalia.slf4jtest` package so the test sources stay unchanged. The slf4j-api upgrade is kept.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -322,7 +322,7 @@
     <!-- Plugin test deps -->
     <dependency>
-      <groupId>uk.org.lidalia</groupId>
-      <artifactId>slf4j-test</artifactId>
-      <version>1.2.0</version>
+      <groupId>com.github.valfirst</groupId>
+      <artifactId>slf4j-test</artifactId>
+      <version>3.0.0</version>
       <scope>test</scope>
     </dependency>
```