The failure comes from `uk.org.lidalia:slf4j-test:1.2.0`. It ships an old `org.slf4j.impl.StaticLoggerBinder`, which slf4j-api 2.x ignores, so the logger falls back to NOP and the test's log capture finds nothing. I'm switching the test dependency to the maintained `com.github.valfirst:slf4j-test` fork, which supports SLF4J 2.x and keeps the `uk.org.lidalia.slf4jtest` API the test uses, so no test code needs to change. The version and exact line numbers are from memory and not verified against the repository, so check them before applying.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -321,7 +321,7 @@
     <!-- Plugin test deps -->
     <dependency>
-      <groupId>uk.org.lidalia</groupId>
+      <groupId>com.github.valfirst</groupId>
       <artifactId>slf4j-test</artifactId>
-      <version>1.2.0</version>
+      <version>3.0.1</version>
       <scope>test</scope>
     </dependency>
```