The `slf4j-test` 1.2.0 library only ships an SLF4J 1.x binding (`StaticLoggerBinder`). SLF4J 2.x ignores it, so `LoggerFactory` falls back to the NOP logger and the test captures no log events. I'm adding `logback-classic` 1.3.16 as a test-scope SLF4J 2 provider, which is the companion-upgrade approach from the knowledge base. I'm also switching the test to capture events with a logback `ListAppender` instead of the `slf4j-test` API. `slf4j-test` stays in the POM, so its binding is simply ignored.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -318,8 +318,13 @@
     <dependency>
       <groupId>uk.org.lidalia</groupId>
       <artifactId>slf4j-test</artifactId>
       <version>1.2.0</version>
       <scope>test</scope>
     </dependency>
+    <dependency>
+      <groupId>ch.qos.logback</groupId>
+      <artifactId>logback-classic</artifactId>
+      <version>1.3.16</version>
+      <scope>test</scope>
+    </dependency>
     <dependency>
       <groupId>org.assertj</groupId>
diff --git a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
--- a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
+++ b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
@@ -22,14 +22,16 @@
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
@@ -44,9 +44,9 @@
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
+  private ListAppender<ILoggingEvent> appender;
@@ -X,9 +Y,20 @@
   private JasmineResultLogger subject = new JasmineResultLogger();
 
-  @AfterEach
-  public void clearLoggers() {
-    TestLoggerFactory.clear();
-  }
+  @BeforeEach
+  public void attachAppender() {
+    appender = new ListAppender<>();
+    appender.start();
+    loggerFor(JasmineResultLogger.class).addAppender(appender);
+  }
+
+  @AfterEach
+  public void detachAppender() {
+    loggerFor(JasmineResultLogger.class).detachAppender(appender);
+  }
+
+  private static Logger loggerFor(Class<?> type) {
+    return (Logger) LoggerFactory.getLogger(type);
+  }
 
   @Test
   public void shouldLogHeader() {
@@ -Z,7 +Z,7 @@
   private void assertMessage(String ... expectedMessages) {
-    List<String> messages = logger.getLoggingEvents()
+    List<String> messages = appender.list
       .stream()
-      .map(loggingEvent -> loggingEvent != null ? loggingEvent.getMessage() : null)
+      .map(loggingEvent -> loggingEvent != null ? loggingEvent.getFormattedMessage() : null)
       .collect(Collectors.toList());
 
     for (String expectedMessage : expectedMessages) {
```