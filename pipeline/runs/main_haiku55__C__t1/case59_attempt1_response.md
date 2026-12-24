The dependency bump to slf4j-api 2.0.3 moved SLF4J to the 2.x provider model. The test logger `uk.org.lidalia:slf4j-test:1.2.0` only ships a 1.x `StaticLoggerBinder`, which SLF4J 2 ignores, so the test's logger captures nothing and the assertions fail. The fix is to swap in a test-logger build that targets SLF4J 2.x, keeping the same API so the test code is unchanged. I haven't verified the exact fork coordinates or its package name against the repository, so treat this as the likely fix rather than a confirmed one.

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
       <groupId>org.assertj</groupId>
```