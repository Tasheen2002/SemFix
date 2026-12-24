The failure comes from the test-scope `uk.org.lidalia:slf4j-test:1.2.0`. It ships an SLF4J 1.x `StaticLoggerBinder`, which slf4j-api 2.x ignores, so SLF4J falls back to NOP and the test's `TestLoggerFactory` captures no events. The fix is to swap in an SLF4J 2-compatible test logger that keeps the same `uk.org.lidalia.slf4jtest` API, so the test sources stay unchanged. I have not verified the coordinates or package names of that fork against Maven Central, so the build should be checked.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -328,7 +328,7 @@
     <!-- Plugin test deps -->
     <dependency>
-      <groupId>uk.org.lidalia</groupId>
+      <groupId>com.github.valfirst</groupId>
       <artifactId>slf4j-test</artifactId>
-      <version>1.2.0</version>
+      <version>3.0.0</version>
       <scope>test</scope>
     </dependency>
```