The failure comes from the test logger, not the code under test. `uk.org.lidalia:slf4j-test:1.2.0` is an SLF4J 1.x test binding (`StaticLoggerBinder`). SLF4J 2.x ignores it, so `LoggerFactory` falls back to the NOP logger, nothing is recorded, and `JasmineResultLoggerTest` finds no messages. I'm swapping in `com.github.valfirst:slf4j-test`, a fork that supports SLF4J 2 and, as I recall, keeps the `uk.org.lidalia.slf4jtest` package, so the test sources don't need to change. I haven't verified that package claim or the exact version number, so check both if the build fails.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -322,8 +322,8 @@
     <!-- Plugin test deps -->
     <dependency>
-      <groupId>uk.org.lidalia</groupId>
+      <groupId>com.github.valfirst</groupId>
       <artifactId>slf4j-test</artifactId>
-      <version>1.2.0</version>
+      <version>3.0.1</version>
       <scope>test</scope>
     </dependency>
     <dependency>
```