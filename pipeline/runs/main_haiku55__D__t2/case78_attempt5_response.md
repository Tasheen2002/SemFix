The slf4j-test 1.2.0 library ships an SLF4J 1.x binding (`StaticLoggerBinder`), which SLF4J 2.x ignores, so the logger falls back to NOP and records no events. I'm swapping in `com.github.valfirst:slf4j-test`, a fork that supports SLF4J 2.x and keeps the `uk.org.lidalia.slf4jtest` API the test uses. The version `3.0.1` is from memory and not verified, so check that it resolves. The test code and the slf4j-api 2.0.2 upgrade stay unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -330,8 +330,8 @@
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