The failure is a provider mismatch. `slf4j-test` 1.2.0 ships an SLF4J 1.7 binding (`StaticLoggerBinder`), which SLF4J 2.x ignores, so `LoggerFactory` falls back to NOP and the `TestLogger` never receives events. No SLF4J 2 build of `slf4j-test` exists, so I'm replacing its capture with a logback `ListAppender` on the SLF4J-2 provider `logback-classic` 1.3.5 (test scope). The assertions stay the same. `slf4j-test` is left in place so nothing else that references it breaks.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -318,7 +318,14 @@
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
@@ -41,9 +43,9 @@
 public class JasmineResultLoggerTest {
 
-  private static final Function<LoggingEvent, String> EVENT_MESSAGE_FUNCTION = new Function<LoggingEvent, String>() {
+  private static final Function<ILoggingEvent, String> EVENT_MESSAGE_FUNCTION = new Function<ILoggingEvent, String>() {
     @Nullable
     @Override
-    public String apply(@Nullable LoggingEvent loggingEvent) {
+    public String apply(@Nullable ILoggingEvent loggingEvent) {
       return loggingEvent != null ? loggingEvent.getMessage() : null;
     }
   };
@@ -62,4 +64,5 @@
 
-  private TestLogger logger = TestLoggerFactory.getTestLogger(JasmineResultLogger.class);
+  private Logger logger = (Logger) LoggerFactory.getLogger(JasmineResultLogger.class);
+  private ListAppender<ILoggingEvent> appender = new ListAppender<>();
 
   @Mock
@@ -72,6 +76,13 @@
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
@@ -90,3 +100,3 @@
   private void assertMessage(String ... expectedMessages) {
-    List<String> messages = logger.getLoggingEvents()
+    List<String> messages = appender.list
       .stream()
```