The `slf4j-test` 1.2.0 library only ships an SLF4J 1.x binding (`org/slf4j/impl/StaticLoggerBinder`). With slf4j-api 2.0.1 that binding is ignored, so SLF4J falls back to the NOP logger and `TestLoggerFactory` never receives the logging events the test asserts on. The fix is to switch the test-scoped logger to the SLF4J 2 compatible fork, `com.github.valfirst:slf4j-test`, which keeps the same `uk.org.lidalia.slf4jtest` API so the test code stays unchanged. The hunk below covers only the `groupId` and `version` lines, which are the only lines that change.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -326,5 +326,5 @@
-      <groupId>uk.org.lidalia</groupId>
+      <groupId>com.github.valfirst</groupId>
       <artifactId>slf4j-test</artifactId>
-      <version>1.2.0</version>
+      <version>3.0.0</version>
       <scope>test</scope>
     </dependency>
```