The dependency change causes this. slf4j-api 2.0 no longer uses the 1.7-style `StaticLoggerBinder` and instead needs an `SLF4JServiceProvider`. The test helper `uk.org.lidalia:slf4j-test:1.2.0` only supplies the old 1.7 binder, so SLF4J falls back to the no-op logger. `TestLoggerFactory` then records no events, and the assertions fail.

The fix is to swap in a slf4j-test build that targets SLF4J 2.x. I'm using the `com.github.valfirst:slf4j-test` fork, which keeps the same `uk.org.lidalia.slf4jtest` package, so the test sources stay unchanged. The version is my best recollection and should be checked against Maven Central before merging. The dependency update itself is untouched.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -323,6 +323,6 @@
     <dependency>
-      <groupId>uk.org.lidalia</groupId>
-      <artifactId>slf4j-test</artifactId>
-      <version>1.2.0</version>
+      <groupId>com.github.valfirst</groupId>
+      <artifactId>slf4j-test</artifactId>
+      <version>3.0.0</version>
       <scope>test</scope>
     </dependency>
```