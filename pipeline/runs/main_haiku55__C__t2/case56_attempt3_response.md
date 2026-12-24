The dependency bump to slf4j-api 2.0.1 leaves `uk.org.lidalia:slf4j-test:1.2.0` without a usable binding. That library only supplies a SLF4J 1.7 `StaticLoggerBinder`, which slf4j 2.x ignores, so logging falls back to NOP and nothing is captured. The fix is to switch the test to logback's `ListAppender` (logback 1.4.x supports SLF4J 2) and keep the same assertions. The pom gets a test-scoped `logback-classic` dependency.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -320,6 +320,12 @@
       <groupId>uk.org.lidalia</groupId>
       <artifactId>slf4j-test</artifactId>
       <version>1.2.0</version>
       <scope>test</scope>
     </dependency>
+    <dependency>
+      <groupId>ch.qos.logback</groupId>
+      <artifactId>logback-classic</artifactId>
+      <version>1.4.11</version>
+      <scope>test</scope>
+    </dependency>
     <dependency>
diff --git a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
--- a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
+++ b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
@@ -22,13 +22,15 @@
 import com.github.searls.jasmine.model.JasmineResult;
 import org.assertj.core.api.Assertions;
 import org.junit.jupiter.api.AfterEach;
+import org.junit.jupiter.api.BeforeEach;
 import org.junit.jupiter.api.Test;
 import org.junit.jupiter.api.extension.ExtendWith;
 import org.mockito.InjectMocks;
 import org.mockito.Mock;
 import org.mockito.junit.jupiter.MockitoExtension;
-import uk.org.lidalia.slf4jtest.LoggingEvent;
-import uk.org.lidalia.slf4jtest.TestLogger;
-import uk.org.lidalia.slf4jtest.TestLoggerFactory;
+import ch.qos.logback.classic.Logger;
+import ch.qos.logback.classic.spi.ILoggingEvent;
+import ch.qos.logback.core.read.ListAppender;
+import org.slf4j.LoggerFactory;
 
 import javax.annotation.Nullable;
@@ -40,13 +42,5 @@
 public class JasmineResultLoggerTest {
 
-  private static final Function<LoggingEvent, String> EVENT_MESSAGE_FUNCTION = new Function<LoggingEvent, String>() {
-    @Nullable
-    @Override
-    public String apply(@Nullable LoggingEvent loggingEvent) {
-      return loggingEvent != null ? loggingEvent.getMessage() : null;
-    }
-  };
-
-  private TestLogger logger = TestLoggerFactory.getTestLogger(JasmineResultLogger.class);
+  private ListAppender<ILoggingEvent> logger;
 
   @Mock
@@ -59,16 +53,24 @@
   private JasmineResultLogger subject = new JasmineResultLogger();
 
-  @AfterEach
+  @BeforeEach
+  public void attachAppender() {
+    logger = new ListAppender<>();
+    logger.start();
+    ((Logger) LoggerFactory.getLogger(JasmineResultLogger.class)).addAppender(logger);
+  }
+
+  @AfterEach
   public void clearLoggers() {
-    TestLoggerFactory.clear();
+    ((Logger) LoggerFactory.getLogger(JasmineResultLogger.class)).detachAppender(logger);
+    logger.stop();
   }
 
   @Test
@@ -80,3 +80,3 @@
   private void assertMessage(String ... expectedMessages) {
-    List<String> messages = logger.getLoggingEvents()
+    List<String> messages = logger.list
       