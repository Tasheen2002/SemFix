The failing test still uses the SLF4J 1.x test logger `uk.org.lidalia:slf4j-test:1.2.0`. Its `StaticLoggerBinder` is ignored under slf4j-api 2.x, so SLF4J falls back to NOP and the log assertions fail. The fix is to switch to the SLF4J 2-compatible fork, `io.github.valfirst.slf4j-test`, which keeps the same API (`TestLoggerFactory`, `TestLogger`, `LoggingEvent`), and update the test imports to match. The `3.0.0` version is my best recollection of a published release, so verify it resolves.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -316,7 +316,7 @@
     <!-- Plugin test deps -->
     <dependency>
-      <groupId>uk.org.lidalia</groupId>
-      <artifactId>slf4j-test</artifactId>
-      <version>1.2.0</version>
+      <groupId>io.github.valfirst.slf4j-test</groupId>
+      <artifactId>slf4j-test</artifactId>
+      <version>3.0.0</version>
       <scope>test</scope>
     </dependency>
diff --git a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
--- a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
+++ b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
@@ -27,5 +27,5 @@
 import org.mockito.Mock;
 import org.mockito.junit.jupiter.MockitoExtension;
-import uk.org.lidalia.slf4jtest.LoggingEvent;
-import uk.org.lidalia.slf4jtest.TestLogger;
-import uk.org.lidalia.slf4jtest.TestLoggerFactory;
+import io.github.valfirst.slf4jtest.LoggingEvent;
+import io.github.valfirst.slf4jtest.TestLogger;
+import io.github.valfirst.slf4jtest.TestLoggerFactory;
 
 import javax.annotation.Nullable;
```