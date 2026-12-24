The slf4j 2.x API discovers its backend through the ServiceLoader mechanism, not the old `StaticLoggerBinder` lookup. `slf4j-test` 1.2.0 only ships a 1.7-style binder, so SLF4J reports "No SLF4J providers were found" and falls back to the NOP logger. The test then captures zero log events and the assertions fail. The fix is to add `logback-classic` 1.4.14 as a test-scoped dependency, which provides a 2.x-compatible binding and runs on Java 8. The test then captures events with Logback's `ListAppender` instead of `slf4j-test`. The assertions are unchanged, and the `slf4j-test` dependency stays in place.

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
+      <version>1.4.14</version>
+      <scope>test</scope>
+    </dependency>
     <dependency>
       <groupId>org.assertj</groupId>
       <artifactId>assertj-core</artifactId>
diff --git a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
--- a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
+++ b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
@@ -21,9 +21,11 @@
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
@@ -41,20 +43,27 @@
   private static final Function<LoggingEvent, String> EVENT_MESSAGE_FUNCTION = new Function<LoggingEvent, String>() {
     @Nullable
     @Override
-    public String apply(@Nullable LoggingEvent loggingEvent) {
+    public String apply(@Nullable ILoggingEvent loggingEvent) {
       return loggingEvent != null ? loggingEvent.getMessage() : null;
     }
   };
-  private TestLogger logger = TestLoggerFactory.getTestLogger(JasmineResultLogger.class);
+  private ListAppender<ILoggingEvent> logger;
   @Mock
   private JasmineResult jasmineResult;
   @InjectMocks
   private JasmineResultLogger subject = new JasmineResultLogger();
+  @BeforeEach
+  public void attachAppender() {
+    logger = new ListAppender<>();
+    logger.start();
+    ((Logger) LoggerFactory.getLogger(JasmineResultLogger.class)).addAppender(logger);
+  }
+
   @AfterEach
   public void clearLoggers() {
-    TestLoggerFactory.clear();
+    ((Logger) LoggerFactory.getLogger(JasmineResultLogger.class)).detachAppender(logger);
   }
@@ -79,4 +88,4 @@
   private void assertMessage(String ... expectedMessages) {
-    List<String> messages = logger.getLoggingEvents()
+    List<String> messages = logger.list
       .stream()
       .map(loggingEvent -> loggingEvent != null ? loggingEvent.getMessage() : null)
```