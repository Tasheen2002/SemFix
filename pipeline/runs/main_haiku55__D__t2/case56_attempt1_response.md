The breakage comes from `uk.org.lidalia:slf4j-test:1.2.0`. It only provides a legacy SLF4J 1.x `StaticLoggerBinder`, which slf4j-api 2.x ignores, so `LoggerFactory` falls back to NOP and the test's `TestLogger` never records events. I'm not aware of an SLF4J 2 release of slf4j-test, so the fix adds an SLF4J 2 provider (logback-classic 1.3.5, test scope) and has `JasmineResultLoggerTest` capture events with a logback `ListAppender`. The `slf4j-test` dependency stays in place.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -330,9 +330,15 @@
     <!-- Plugin test deps -->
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
@@ -22,11 +22,13 @@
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
 import java.util.List;
@@ -44,5 +46,5 @@
   private static final Function<LoggingEvent, String> EVENT_MESSAGE_FUNCTION = new Function<LoggingEvent, String>() {
     @Nullable
     @Override
-    public String apply(@Nullable LoggingEvent loggingEvent) {
-      return loggingEvent != null ? loggingEvent.getMessage() : null;
+    public String apply(@Nullable ILoggingEvent loggingEvent) {
+      return loggingEvent != null ? loggingEvent.getFormattedMessage() : null;
     }
   };
@@ -51,13 +53,20 @@
 
-  private TestLogger logger = TestLoggerFactory.getTestLogger(JasmineResultLogger.class);
+  private ListAppender<ILoggingEvent> appender;
+  private Logger logger;
 
   @Mock
   private JasmineResult jasmineResult;
 
   @InjectMocks
   private JasmineResultLogger subject = new JasmineResultLogger();
 
+  @BeforeEach
+  public void attachAppender() {
+    logger = (Logger) LoggerFactory.getLogger(JasmineResultLogger.class);
+    appender = new ListAppender<>();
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
@@ -80,8 +89,8 @@
   private void assertMessage(String ... expectedMessages) {
-    List<String> messages = logger.getLoggingEvents()
+    List<String> messages = appender.list
       .stream()
-      .map(loggingEvent -> loggingEvent != null ? loggingEvent.getMessage() : null)
+      .map(loggingEvent -> loggingEvent != null ? loggingEvent.getFormattedMessage() : null)
       .collect(Collectors.toList());
 
     for (String expectedMessage : expectedMessages) {
```