The failure comes from `uk.org.lidalia:slf4j-test:1.2.0`. It is an SLF4J 1.x binding (`org.slf4j.impl.StaticLoggerBinder`), so SLF4J 2.x ignores it and falls back to NOP. The test's `TestLogger` then never receives events. I'll swap it for logback-classic 1.3.5, which provides SLF4J 2 support, and capture events with logback's `ListAppender` in the test. The assertions stay the same.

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
@@ -22,14 +22,15 @@
 import com.github.searls.jasmine.model.JasmineResult;
 import org.assertj.core.api.Assertions;
+import ch.qos.logback.classic.Logger;
+import ch.qos.logback.classic.spi.ILoggingEvent;
+import ch.qos.logback.core.read.ListAppender;
+import org.slf4j.LoggerFactory;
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
 
 import javax.annotation.Nullable;
 import java.util.List;
@@ -44,28 +45,32 @@
   private static final Function<LoggingEvent, String> EVENT_MESSAGE_FUNCTION = new Function<LoggingEvent, String>() {
     @Nullable
     @Override
-    public String apply(@Nullable LoggingEvent loggingEvent) {
+    public String apply(@Nullable ILoggingEvent loggingEvent) {
       return loggingEvent != null ? loggingEvent.getMessage() : null;
     }
   };
 
-  private TestLogger logger = TestLoggerFactory.getTestLogger(JasmineResultLogger.class);
+  private Logger logger;
+  private ListAppender<ILoggingEvent> appender;
 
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
   }
 
@@ -66,7 +72,7 @@
   private void assertMessage(String ... expectedMessages) {
-    List<String> messages = logger.getLoggingEvents()
+    List<String> messages = appender.list
       .stream()
       .map(loggingEvent -> loggingEvent != null ? loggingEvent.getMessage() : null)
       .collect(Collectors.toList());
```