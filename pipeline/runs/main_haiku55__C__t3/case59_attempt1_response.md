The new `slf4j-api` 2.x no longer finds the `StaticLoggerBinder` that `uk.org.lidalia:slf4j-test:1.2.0` provides, so SLF4J falls back to a no-op logger and the test logger never receives events. I'm replacing it with the SLF4J 2.x-compatible fork `com.github.valfirst:slf4j-test`, which keeps the same test API, so the test sources don't need changes. The hunk line numbers are estimated from the omitted-section layout, so the context lines are what matter when applying.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -320,6 +320,6 @@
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