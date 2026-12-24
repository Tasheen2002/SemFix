The slf4j-test 1.2.0 library only works with SLF4J 1.7. It binds through `StaticLoggerBinder`, which SLF4J 2.x ignores, so the test logger never receives events. I'm switching the test dependency to `com.github.valfirst:slf4j-test`, a maintained fork that supports SLF4J 2.x and keeps the `uk.org.lidalia.slf4jtest` package the tests import. The SLF4J API stays at 2.0.2 and no test code changes.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -330,6 +330,6 @@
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