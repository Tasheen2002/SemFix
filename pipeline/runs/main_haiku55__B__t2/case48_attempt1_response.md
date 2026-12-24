slf4j-test 1.2.0 is an SLF4J 1.x binding (`org.slf4j.impl.StaticLoggerBinder`). SLF4J 2.x ignores it, so the logger falls back to NOP and `TestLoggerFactory` never records events. I add logback-classic 1.3.5 as a test-scope SLF4J 2 provider and have the test capture events with a logback `ListAppender` on the `JasmineResultLogger` logger. The assertions stay the same. I keep slf4j-test in the pom so other tests that might use it still compile.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -300,9 +300,15 @@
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
diff --git a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
--- a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
+++ b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
@@ -20,16 +20,18 @@
 package com.github.searls.jasmine.format;
 
+import ch.qos.logback.classic.Logger;
+import ch.qos.logback.classic.spi.ILoggingEvent;
+import ch.qos.logback.core.read.ListAppender;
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
+import org.slf4j.LoggerFactory;
 
 import javax.annotation.Nullable;
 import java.util.List;
@@ -38,10 +40,10 @@
 
 @ExtendWith(MockitoExtension.class)
 public class JasmineResultLoggerTest {
 
-  private static final Function<LoggingEvent, String> EVENT_MESSAGE_FUNCTION = new Function<LoggingEvent, String>() {
+  private static final Function<ILoggingEvent, String> EVENT_MESSAGE_FUNCTION = new Function<ILoggingEvent, String>() {
     @Nullable
     @Override
-    public String apply(@Nullable LoggingEvent loggingEvent) {
+    public String apply(@Nullable ILoggingEvent loggingEvent) {
-      return loggingEvent != null ? loggingEvent.getMessage() : null;
+      return loggingEvent != null ? loggingEvent.getFormattedMessage() : null;
     }
   };
 
-  private TestLogger logger = TestLoggerFactory.getTestLogger(JasmineResultLogger.class);
+  private final Logger logger = (Logger) LoggerFactory.getLogger(JasmineResultLogger.class);
+  private final ListAppender<ILoggingEvent> appender = new ListAppender<>();
 
   @Mock
   private JasmineResult jasmineResult;
@@ -60,10 +62,16 @@
   @InjectMocks
   private JasmineResultLogger subject = new JasmineResultLogger();
 
-  @AfterEach
-  public void clearLoggers() {
-    TestLoggerFactory.clear();
-  }
+  @BeforeEach
+  public void attachAppender() {
+    appender.start();
+    logger.addAppender(appender);
+  }
+
+  @AfterEach
+  public void clearLoggers() {
+    logger.detachAppender(appender);
+    appender.stop();
+  }
 
   @Test
   public void shouldLogHeader() {
@@ -80,8 +88,8 @@
   private void assertMessage(String ... expectedMessages) {
-    List<String> messages = logger.getLoggingEvents()
+    List<String> messages = appender.list
       .stream()
-      .map(loggingEvent -> loggingEvent != null ? loggingEvent.getMessage() : null)
+      .map(loggingEvent -> loggingEvent != null ? loggingEvent.getFormattedMessage() : null)
       .collect(Collectors.toList());
 
     for (String expectedMessage : expectedMessages) {
```