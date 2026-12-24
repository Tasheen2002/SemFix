The dependency update moved slf4j-api to 2.x, which only discovers providers through `META-INF/services`. The test's `slf4j-test` 1.2.0 only ships a 1.7-style `StaticLoggerBinder`, so SLF4J falls back to the NOP logger and nothing is captured. The fix adds a test-scoped SLF4J 2 provider (logback-classic 1.3.5) and switches the test's log capture to a Logback `ListAppender`. The `slf4j-test` dependency stays in place, and the assertions are unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -316,6 +316,12 @@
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
diff --git a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
--- a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
+++ b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
@@ -23,10 +23,12 @@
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
 
 import javax.annotation.Nullable;
 import java.util.List;
@@ -44,20 +46,28 @@
   private static final Function<LoggingEvent, String> EVENT_MESSAGE_FUNCTION = new Function<LoggingEvent, String>() {
     @Nullable
     @Override
     public String apply(@Nullable LoggingEvent loggingEvent) {
       return loggingEvent != null ? loggingEvent.getMessage() : null;
     }
   };
 
-  private TestLogger logger = TestLoggerFactory.getTestLogger(JasmineResultLogger.class);
+  private final Logger logger = (Logger) LoggerFactory.getLogger(JasmineResultLogger.class);
+  private final ListAppender<ILoggingEvent> appender = new ListAppender<>();
 
   @Mock
   private JasmineResult jasmineResult;
 
   @InjectMocks
   private JasmineResultLogger subject = new JasmineResultLogger();
 
+  @BeforeEach
+  public void attachAppender() {
+    appender.start();
+    logger.addAppender(appender);
+  }
+
   @AfterEach
   public void clearLoggers() {
-    TestLoggerFactory.clear();
+    logger.detachAppender(appender);
+    appender.stop();
   }
 
   @Test
@@ -83,4 +93,4 @@
   private void assertMessage(String ... expectedMessages) {
     List<String> messages = logger.getLoggingEvents()
       .stream()
-      .map(loggingEvent -> loggingEvent != null ? loggingEvent.getMessage() : null)
+      .map(loggingEvent -> loggingEvent != null ? loggingEvent.getFormattedMessage() : null)
       .collect(Collectors.toList());
 
     for (String expectedMessage : expectedMessages) {
```