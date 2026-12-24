The failing test uses `uk.org.lidalia:slf4j-test` 1.2.0, which is an SLF4J 1.x binding (`org.slf4j.impl.StaticLoggerBinder`). SLF4J 2.x ignores it, so `LoggerFactory` falls back to NOP and nothing is captured. I'll add an SLF4J 2-compatible provider (`logback-classic` 1.3.5, test scope) and switch the test's log capture from `TestLoggerFactory` to a logback `ListAppender`. The assertions stay the same.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -327,6 +327,12 @@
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
@@ -20,22 +20,24 @@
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
 import java.util.function.Function;
 import java.util.stream.Collectors;
 
 import static org.mockito.Mockito.when;
 
 @ExtendWith(MockitoExtension.class)
 public class JasmineResultLoggerTest {
 
-  private static final Function<LoggingEvent, String> EVENT_MESSAGE_FUNCTION = new Function<LoggingEvent, String>() {
+  private static final Function<ILoggingEvent, String> EVENT_MESSAGE_FUNCTION = new Function<ILoggingEvent, String>() {
     @Nullable
     @Override
-    public String apply(@Nullable LoggingEvent loggingEvent) {
-      return loggingEvent != null ? loggingEvent.getMessage() : null;
+    public String apply(@Nullable ILoggingEvent loggingEvent) {
+      return loggingEvent != null ? loggingEvent.getFormattedMessage() : null;
     }
   };
 
-  private TestLogger logger = TestLoggerFactory.getTestLogger(JasmineResultLogger.class);
+  private Logger logger;
+  private ListAppender<ILoggingEvent> appender;
 
   @Mock
   private JasmineResult jasmineResult;
@@ -47,8 +49,17 @@
   @AfterEach
   public void clearLoggers() {
-    TestLoggerFactory.clear();
+    logger.detachAppender(appender);
+  }
+
+  @BeforeEach
+  public void attachAppender() {
+    logger = (Logger) LoggerFactory.getLogger(JasmineResultLogger.class);
+    appender = new ListAppender<>();
+    appender.start();
+    logger.addAppender(appender);
   }
 
   @Test
   public void shouldLogHeader() {
     subject.log(jasmineResult);
     assertMessage(JasmineResultLogger.HEADER);
   }
@@ -65,9 +76,9 @@
   private void assertMessage(String ... expectedMessages) {
-    List<String> messages = logger.getLoggingEvents()
+    List<String> messages = appender.list
       .stream()
-      .map(loggingEvent -> loggingEvent != null ? loggingEvent.getMessage() : null)
+      .map(loggingEvent -> loggingEvent != null ? loggingEvent.getFormattedMessage() : null)
       .collect(Collectors.toList());
 
     for (String expectedMessage : expectedMessages) {
```