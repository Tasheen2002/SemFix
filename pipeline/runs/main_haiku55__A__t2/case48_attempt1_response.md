The `slf4j-test` 1.2.0 library only ships a 1.7-style `StaticLoggerBinder`. SLF4J 2.x ignores it, so no provider is found, the NOP logger is used, and the test's captured-event list stays empty. I'm adding a test-scoped `logback-classic` 1.4.5 (which works with SLF4J 2.x) as the provider. The test now captures events with a Logback `ListAppender` instead of `TestLoggerFactory`. The assertions are unchanged. The `slf4j-api` upgrade stays, and `slf4j-test` is kept so other tests that import it still compile.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -392,6 +392,12 @@
     <dependency>
       <groupId>uk.org.lidalia</groupId>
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
@@ -18,40 +18,36 @@
  */
 package com.github.searls.jasmine.format;
 
 import com.github.searls.jasmine.model.JasmineResult;
+import ch.qos.logback.classic.Logger;
+import ch.qos.logback.classic.spi.ILoggingEvent;
+import ch.qos.logback.core.read.ListAppender;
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
+import org.slf4j.LoggerFactory;
 
-import javax.annotation.Nullable;
 import java.util.List;
-import java.util.function.Function;
 import java.util.stream.Collectors;
 
 import static org.mockito.Mockito.when;
 
 @ExtendWith(MockitoExtension.class)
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
+  private ListAppender<ILoggingEvent> appender;
 
   @Mock
   private JasmineResult jasmineResult;
 
   @InjectMocks
   private JasmineResultLogger subject = new JasmineResultLogger();
 
+  @BeforeEach
+  public void attachAppender() {
+    Logger logger = (Logger) LoggerFactory.getLogger(JasmineResultLogger.class);
+    appender = new ListAppender<>();
+    appender.start();
+    logger.addAppender(appender);
+  }
+
   @AfterEach
   public void clearLoggers() {
-    TestLoggerFactory.clear();
+    Logger logger = (Logger) LoggerFactory.getLogger(JasmineResultLogger.class);
+    logger.detachAppender(appender);
+    appender.stop();
   }
 
   @Test
@@ -71,11 +67,10 @@
   }
 
   private void assertMessage(String ... expectedMessages) {
-    List<String> messages = logger.getLoggingEvents()
+    List<String> messages = appender.list
       .stream()
-      .map(loggingEvent -> loggingEvent != null ? loggingEvent.getMessage() : null)
+      .map(ILoggingEvent::getFormattedMessage)
       .collect(Collectors.toList());
 
     for (String expectedMessage : expectedMessages) {
```