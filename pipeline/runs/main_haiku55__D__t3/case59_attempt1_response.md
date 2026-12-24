The `slf4j-test` 1.2.0 test double only ships a SLF4J 1.x binding (`StaticLoggerBinder`). SLF4J 2.x ignores it and falls back to a no-op logger, so the test's logger never captures events. I'm replacing it with `com.github.valfirst:slf4j-test` 3.0.1, a SLF4J 2-compatible fork that keeps the `uk.org.lidalia.slf4jtest` API, so the test code stays unchanged. The `slf4j-api` upgrade is kept.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -340,7 +340,7 @@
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
```