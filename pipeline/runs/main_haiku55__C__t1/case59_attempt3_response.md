The `slf4j-test` 1.2.0 library only ships an SLF4J 1.x binder (`StaticLoggerBinder`), which SLF4J 2.x ignores. The logger therefore falls back to NOP and captures nothing. I'm keeping slf4j-api at 2.0.3 and adding `logback-classic` 1.4.x as a test dependency, which is a native SLF4J 2 provider. The test now attaches a Logback `ListAppender` to the logger under test instead of using `TestLoggerFactory`. The test methods and assertions are unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -317,6 +317,12 @@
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
@@ -20,75 +20,75 @@
 package com.github.searls.jasmine.format;
 
-import com.github.searls.jasmine.model.JasmineResult;
-import org.assertj.core.api.Assertions;
-import org.junit.jupiter.api.AfterEach;
-import org.junit.jupiter.api.Test;
-import org.junit.jupiter.api.extension.ExtendWith;
-import org.mockito.InjectMocks;
-import org.mockito.Mock;
-import org.mockito.junit.jupiter.MockitoExtension;
-import uk.org.lidalia.slf4jtest.LoggingEvent;
-import uk.org.lidalia.slf4jtest.TestLogger;
-import uk.org.lidalia.slf4jtest.TestLoggerFactory;
-
-import javax.annotation.Nullable;
-import java.util.List;
-import java.util.function.Function;
-import java.util.stream.Collectors;
-
-import static org.mockito.Mockito.when;
-
-@ExtendWith(MockitoExtension.class)
-public class JasmineResultLoggerTest {
-
-  private static final Function<LoggingEvent, String> EVENT_MESSAGE_FUNCTION = new Function<LoggingEvent, String>() {
-    @Nullable
-    @Override
-    public String apply(@Nullable LoggingEvent loggingEvent) {
-      return loggingEvent != null ? loggingEvent.getMessage() : null;
-    }
-  };
-
-  private TestLogger logger = TestLoggerFactory.getTestLogger(JasmineResultLogger.class);
-
-  @Mock
-  private JasmineResult jasmineResult;
-
-  @InjectMocks
-  private JasmineResultLogger subject = new JasmineResultLogger();
-
-  @AfterEach
-  public void clearLoggers() {
-    TestLoggerFactory.clear();
-  }
-
-  @Test
-  public void shouldLogHeader() {
-    subject.log(jasmineResult);
-    assertMessage(JasmineResultLogger.HEADER);
-  }
-
-  @Test
-  public void shouldLogDetails() {
-    String details = "Fake Details";
-    when(jasmineResult.getDetails()).thenReturn(details);
-
-    subject.log(jasmineResult);
-
-    assertMessage(JasmineResultLogger.HEADER);
-    assertMessage(details);
-  }
-
-  private void assertMessage(String ... expectedMessages) {
-    List<String> messages = logger.getLoggingEvents()
-      .stream()
-      .map(loggingEvent -> loggingEvent != null ? loggingEvent.getMessage() : null)
-      .collect(Collectors.toList());
-
-    for (String expectedMessage : expectedMessages) {
-      Assertions.assertThat(messages)
-        .describedAs("Expected %s to be logged.", expectedMessage)
-        .contains(expectedMessage);
-    }
-  }
-}
+import ch.qos.logback.classic.Logger;
+import ch.qos.logback.classic.spi.ILoggingEvent;
+import ch.qos.logback.core.read.ListAppender;
+import com.github.searls.jasmine.model.JasmineResult;
+import org.assertj.core.api.Assertions;
+import org.junit.jupiter.api.AfterEach;
+import org.junit.jupiter.api.BeforeEach;
+import org.junit.jupiter.api.Test;
+import org.junit.jupiter.api.extension.ExtendWith;
+import org.mockito.InjectMocks;
+import org.mockito.Mock;
+import org.mockito.junit.jupiter.MockitoExtension;
+import org.slf4j.LoggerFactory;
+
+import java.util.List;
+import java.util.stream.Collectors;
+
+import static org.mockito.Mockito.when;
+
+@ExtendWith(MockitoExtension.class)
+public class JasmineResultLoggerTest {
+
+  private ListAppender<ILoggingEvent> appender;
+  private Logger logger;
+
+  @Mock
+  private JasmineResult jasmineResult;
+
+  @InjectMocks
+  private JasmineResultLogger subject = new JasmineResultLogger();
+
+  @BeforeEach
+  public void attachAppender() {
+    logger = (Logger) LoggerFactory.getLogger(JasmineResultLogger.class);
+    appender = new ListAppender<>();
+    appender.start();
+    logger.addAppender(appender);
+  }
+
+  @AfterEach
+  public void detachAppender() {
+    logger.detachAppender(appender);
+  }
+
+  @Test
+  public void shouldLogHeader() {
+    subject.log(jasmineResult);
+    assertMessage(JasmineResultLogger.HEADER);
+  }
+
+  @Test
+  public void shouldLogDetails() {
+    String details = "Fake Details";
+    when(jasmineResult.getDetails()).thenReturn(details);
+
+    subject.log(jasmineResult);
+
+    assertMessage(JasmineResultLogger.HEADER);
+    assertMessage(details);
+  }
+
+  private void assertMessage(String ... expectedMessages) {
+    List<String> messages = appender.list.stream()
+      .map(ILoggingEvent::getFormattedMessage)
+      .collect(Collectors.toList());
+
+    for (String expectedMessage : expectedMessages) {
+      Assertions.assertThat(messages)
+        .describedAs("Expected %s to be logged.", expectedMessage)
+        .contains(expectedMessage);
+    }
+  }
+}
```