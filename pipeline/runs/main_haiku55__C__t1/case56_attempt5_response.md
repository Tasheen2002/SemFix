The failure comes from the test-only logging stub. `uk.org.lidalia:slf4j-test:1.2.0` provides a 1.7-style `StaticLoggerBinder`, which slf4j-api 2.x ignores. SLF4J then falls back to a no-op logger, so `TestLoggerFactory` captures no events and the assertions fail. I'm switching the test dependency to `com.github.valfirst:slf4j-test`, a fork that supports SLF4J 2.x and keeps the `uk.org.lidalia.slf4jtest` API, so the test code stays unchanged. I haven't verified the exact artifact version against Maven Central.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -325,8 +325,8 @@
     <!-- Plugin test deps -->
     <dependency>
-      <groupId>uk.org.lidalia</groupId>
-      <artifactId>slf4j-test</artifactId>
-      <version>1.2.0</version>
+      <groupId>com.github.valfirst</groupId>
+      <artifactId>slf4j-test</artifactId>
+      <version>3.0.1</version>
       <scope>test</scope>
     </dependency>
     <dependency>
```