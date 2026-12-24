The update to slf4j-api 2.0.1 breaks the test logger. `uk.org.lidalia:slf4j-test:1.2.0` supplies an old `org.slf4j.impl.StaticLoggerBinder`, which SLF4J 2.x ignores. With no provider, SLF4J falls back to NOP, so `TestLoggerFactory` captures no events and the assertions fail. The fix is to swap in a test logger built for SLF4J 2.x, the `com.github.valfirst:slf4j-test` fork, which I believe keeps the `uk.org.lidalia.slf4jtest` package so the test sources don't change. The version is from memory and the hunk offsets are estimated, so verify both before relying on this.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -310,7 +310,7 @@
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