The `slf4j-test` 1.2.0 library only ships an old `StaticLoggerBinder`, which SLF4J 2.x ignores, so the test logger is replaced with a 2.x-compatible fork (`com.github.valfirst:slf4j-test`). I'm assuming that fork keeps the `uk.org.lidalia.slf4jtest` package, so the test imports stay unchanged. The version number is also an assumption to verify against Maven Central.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -340,6 +340,6 @@
     <dependency>
-      <groupId>uk.org.lidalia</groupId>
+      <groupId>com.github.valfirst</groupId>
       <artifactId>slf4j-test</artifactId>
-      <version>1.2.0</version>
+      <version>3.0.1</version>
       <scope>test</scope>
     </dependency>
```