The `uk.org.lidalia:slf4j-test:1.2.0` test dependency ships an SLF4J 1.x binding (`org/slf4j/impl/StaticLoggerBinder`). SLF4J 2.x ignores it and falls back to NOP, so `TestLoggerFactory` captures nothing and the assertions fail. The fix is to swap in an SLF4J 2-compatible fork of slf4j-test, `com.github.valfirst:slf4j-test`, which I believe keeps the `uk.org.lidalia.slf4jtest` package names, so the test sources need no changes. I haven't compiled this, and the hunk line numbers are approximate; the context lines are copied from the provided pom.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -268,8 +268,8 @@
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
       <version>3.23.1</version>
       <scope>test</scope>
     </dependency>
```