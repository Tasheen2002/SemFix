The SLF4J 1.x test binding `uk.org.lidalia:slf4j-test:1.2.0` supplies `org.slf4j.impl.StaticLoggerBinder`, which SLF4J 2.x ignores. Logging falls back to NOP, so the test's `TestLogger` never receives the events. The fix is to swap in a test logger that implements the SLF4J 2 provider interface. I'm using the `com.github.valfirst:slf4j-test` fork and assuming it keeps the `uk.org.lidalia.slf4jtest` package and the `TestLoggerFactory` API, so the test code is unchanged. I haven't verified that version number or package layout, so this patch may need a small adjustment if the artifact differs.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -325,9 +325,9 @@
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