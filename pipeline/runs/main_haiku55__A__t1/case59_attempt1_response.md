The slf4j-api 2.x line discovers its backend through `SLF4JServiceProvider` rather than the 1.7-style `StaticLoggerBinder`. The `slf4j-test` 1.2.0 jar only ships the old binder, so SLF4J falls back to a NOP logger and `TestLoggerFactory` captures nothing. I'm adding `logback-classic` 1.4.5 (which supports SLF4J 2) as a test-scoped provider, and switching `JasmineResultLoggerTest` to capture events with a Logback `ListAppender`. The `slf4j-test` dependency stays in place so other tests that may import it still compile.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -330,7 +330,13 @@
       <artifactId>slf4j-test</artifactId>
       <version>1.2.0</version>
       <scope>test</scope>
     </dependency>
+    <dependency>
+      <groupId>ch.qos.logback</groupId>
+      <artifactId>logback-classic</artifactId>
+      <version>1.4.5</version>
+      <scope>test</scope>
+    </dependency>
     <dependency>
       <groupId>org.assertj</groupId>
       <artifactId>assertj-core</artifactId>
diff --git a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
--- a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
+++ b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
@@ -21,43 +21,44 @@
 
 import com.github.searls.jasmine.model.JasmineResult;
+import ch.qos.logback.classic.Logger;
+import ch.qos.logback.classic.spi.ILoggingEvent;
+import ch.qos.logback.core.read.ListAppender;
 import org.assertj.core.api.Ass