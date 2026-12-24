The slf4j-test 1.2.0 library only ships an SLF4J 1.x binding (`StaticLoggerBinder`). SLF4J 2.x ignores it, so `LoggerFactory` falls back to NOP and the test's `TestLogger` never receives events. slf4j-test has no SLF4J 2 release, so I replace it with logback-classic 1.3.5, an SLF4J 2 provider. The test now captures log events with a logback `ListAppender` attached to the `JasmineResultLogger` logger. The assertions are unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -300,7 +300,7 @@
     <!-- Plugin test deps -->
     <dependency>
-      <groupId>uk.org.lidalia</groupId>
-      <artifactId>slf4j-test</artifactId>
-      <version>1.2.0</version>
+      <groupId>ch.qos.logback</groupId>
+      <artifactId>logback-classic</artifactId>
+      <version>1.3.5</version>
       <scope>test</scope>
     </dependency>
diff --git a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
--- a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
+++ b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
@@ -24,9 +24,11 @@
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
+import ch.qos.logback.classic.Logger;
+import ch.qos.logback.classic.spi.ILoggingEvent;
+import ch.qos.logback.core.read.ListAppender;
@@ -44,7 +46,7 @@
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
@@ -53,3 +53,3 @@
 
-  private TestLogger logger = TestLoggerFactory.getTestLogger(JasmineResultLogger.class);
+  private ListAppender<ILoggingEvent> appender;
 
@@ -59,5 +61,15 @@
 
-  @AfterEach
-  public void clearLoggers() {
-    TestLoggerFactory.clear();
-  }
+  @BeforeEach
+  public void setUpAppender() {
+    Logger logger = (Logger) LoggerFactory.getLogger(JasmineResultLogger.class);
+    appender = new ListAppender<>();
+    appender.start();
+    logger.addAppender(appender);
+  }
+
+  @AfterEach
+  public void clearLoggers() {
+    Logger logger = (Logger) LoggerFactory.getLogger(JasmineResultLogger.class);
+    logger.detachAppender(appender);
+    appender.list.clear();
+  }
@@ -83,4 +95,4 @@
-    List<String> messages = logger.getLoggingEvents()
+    List<String> messages = appender.list
       .stream()
-      .map(loggingEvent -> loggingEvent != null ? loggingEvent.getMessage() : null)
+      .map(loggingEvent -> loggingEvent != null ? loggingEvent.getFormattedMessage() : null)
       .collect(Collectors.toList());
```