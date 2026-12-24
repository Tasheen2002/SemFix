The `slf4j-test` 1.2.0 library only ships an SLF4J 1.x `StaticLoggerBinder`. SLF4J 2.0.2 ignores that binding and falls back to the NOP logger, so the test logger never records events. I'm switching the test dependency to `com.github.valfirst:slf4j-test` 3.0.0, an SLF4J 2-compatible fork that keeps the `uk.org.lidalia.slf4jtest` package, so the test sources stay unchanged. The version is from memory and was not verified against a repository.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -312,7 +312,7 @@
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