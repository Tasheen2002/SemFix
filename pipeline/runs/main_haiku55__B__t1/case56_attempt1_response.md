The `slf4j-test` 1.2.0 library ships only an SLF4J 1.x `StaticLoggerBinder`. With slf4j-api 2.x that binding is ignored, so SLF4J falls back to the NOP logger and `TestLoggerFactory` captures no events. I add `logback-classic` 1.3.5, an SLF4J 2 provider, as a test dependency. The test then captures log events with a logback `ListAppender` attached to the `JasmineResultLogger` logger, and the assertions stay the same. The `slf4j-test` dependency is left in place. Any other test that still imports `uk.org.lidalia` would need the same treatment; I can't see those files.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -320,6 +320,11 @@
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
@@ -22,16 +22,16 @@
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
 
-import javax.annotation.Nullable;
 import java.util.List;
-import java.util.function.Function;
 import java.util.stream.Collectors;
 
@@ -42,22 +42,25 @@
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
 
-  @AfterEach
-  public void clearLoggers() {
-    TestLoggerFactory.clear();
-  }
+  @BeforeEach
+  public void attachAppender() {
+    appender = new ListAppender<>();
+    appender.start();
+    loggerForSubject().addAppender(appender);
+  }
+
+  @AfterEach
+  public void detachAppender() {
+    loggerForSubject().detachAppender(appender);
+  }
+
+  private static Logger loggerForSubject() {
+    return (Logger) LoggerFactory.getLogger(JasmineResultLogger.class);
+  }
 
@@ -80,7 +80,6 @@
   private void assertMessage(String ... expectedMessages) {
-    List<String> messages = logger.getLoggingEvents()
-      .stream()
-      .map(loggingEvent -> loggingEvent != null ? loggingEvent.getMessage() : null)
-      .collect(Collectors.toList());
+    List<String> messages = appender.list.stream()
+      .map(ILoggingEvent::getFormattedMessage)
+      .collect(Collectors.toList());
 
     for (String expectedMessage : expectedMessages) {
```