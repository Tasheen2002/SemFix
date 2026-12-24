The failure comes from the test-only `uk.org.lidalia:slf4j-test:1.2.0`. It supplies a SLF4J 1.7 binding (`StaticLoggerBinder`), which SLF4J 2.x ignores. With no provider, `LoggerFactory` falls back to NOP, so `TestLoggerFactory` captures no events and the assertions fail. The fix is to swap in a test logger that implements the SLF4J 2 provider interface and keeps the same `uk.org.lidalia.slf4jtest` API, so the test sources stay unchanged. I'm relying on the community SLF4J 2 fork `com.github.valfirst:slf4j-test` keeping those package names, and I haven't verified the exact version number against Maven Central.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -318,7 +318,7 @@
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
     <dependency>
       <groupId>org.assertj</groupId>
       <artifactId>assertj-core</artifactId>
```