The dependency bump to slf4j-api 2.0.6 leaves no SLF4J 2 provider on the test classpath. `slf4j-test` 1.2.0 only ships a 1.7 `StaticLoggerBinder`, which SLF4J 2 ignores, so the logger falls back to NOP and records nothing. The fix adds a test-scoped logback-classic 1.3.5 (an SLF4J 2 provider that pairs with 2.0.6). The test then captures events with a logback `ListAppender` instead of the `slf4j-test` API. The `slf4j-test` dependency stays in place in case other tests still use it.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -318,9 +318,15 @@
     <dependency>
       <groupId>uk.org.lidalia</groupId>
       <artifactId>slf4j-test</artifactId>
       <version>1.2.0</version>
       <scope>test</scope>
     </dependency>
+    <dependency>
+      <groupId>ch.qos.logback</groupId>
+      <artifactId>logback-classic</artifactId>
+      <version>1.3.5</version>
+      <scope>test</scope>
+    </dependency>
     <dependency>
       <groupId>org.assertj</groupId>
       <artifactId>assertj-core</artifactId>
diff --git a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java b/src/test/