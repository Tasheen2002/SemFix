The `slf4j-test` 1.2.0 library ships only an SLF4J 1.x binding (`StaticLoggerBinder`). SLF4J 2.0.3 ignores it and falls back to NOP, so `TestLoggerFactory` never captures events. I'm replacing it with the SLF4J 2 provider `logback-classic` 1.3.5 (test scope), and the test now captures log events with a logback `ListAppender` attached to the logger for `JasmineResultLogger`. Other test classes that use `slf4j-test` would need the same treatment; I could not see them, so that is unverified.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -314,7 +314,7 @@
     <!-- Plugin test deps -->
     <dependency>
-      <groupId>uk.org.lidalia</groupId>
-      <artifactId>slf4j-test</artifactId>
-      <version>1.2.0</version>
+      <groupId>ch.qos.logback</groupId>
+      <artifactId>logback-classic</artifactId>
+      <version>1.3.5</version>
       <scope>test</scope>
     </dependency>
diff --git a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
--- a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
+++ b/src/test/java/com/github/