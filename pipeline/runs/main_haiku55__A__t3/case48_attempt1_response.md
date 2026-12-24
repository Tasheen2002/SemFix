The failure comes from the SLF4J 2.x migration. `slf4j-api` 2.x discovers logging providers through `SLF4JServiceProvider` instead of the 1.x `StaticLoggerBinder`. The test-only `uk.org.lidalia:slf4j-test:1.2.0` supplies only the 1.x binder, so SLF4J falls back to a NOP logger and `JasmineResultLoggerTest` never sees the logged messages. The fix is to switch the test dependency to a maintained SLF4J 2-compatible fork of slf4j-test. I believe that fork keeps the `uk.org.lidalia.slf4jtest` package, so the test code stays unchanged. The coordinates and version below are from memory and haven't been checked against Maven Central, so confirm them before relying on this patch.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -318,7 +318,7 @@
     <dependency>
-      <groupId>uk.org.lidalia</groupId>
+      <groupId>com.github.valfirst</groupId>
       <artifactId>slf4j-test</artifactId>
-      <version>1.2.0</version>
+      <version>3.0.1</version>
       <scope>test</scope>
     </dependency>
```