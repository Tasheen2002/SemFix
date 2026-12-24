The `slf4j-test` 1.2.0 dependency is an SLF4J 1.x binding (`org.slf4j.impl.StaticLoggerBinder`). SLF4J 2.x ignores it, so `LoggerFactory` falls back to the NOP logger and the test's log capture sees nothing. No SLF4J 2 build of that library is available to me, so the fix avoids the binding. `JasmineResultLogger` gets a package-private constructor that accepts a `Logger`, and the test injects a Mockito mock and verifies the `info` calls. Production behavior is unchanged, and `slf4j-test` stays in the POM for other tests.

```diff
diff --git a/src/main/java/com/github/searls/jasmine/format/JasmineResultLogger.java b/src/main/java/com/github/searls/jasmine/format/JasmineResultLogger.java
--- a/src/main/java/com/github/searls/jasmine/format/JasmineResultLogger.java
+++ b/src/main/java/com/github/searls/jasmine/format/JasmineResultLogger.java
@@ -27,5 +27,13 @@
 public class JasmineResultLogger {
 
-  private static final Logger LOGGER = LoggerFactory.getLogger(JasmineResultLogger.class);
+  private final Logger logger;
+
+  public JasmineResultLogger() {
+    this(LoggerFactory.getLogger(JasmineResultLogger.class));
+  }
+
+  JasmineResultLogger(Logger logger) {
+    this.logger = logger;
+  }
 
   protected static final String HEADER = "\n" +
@@ -36,6 +44,6 @@
   public void log(JasmineResult result) {
-    LOGGER.info(HEADER);
+    logger.info(HEADER);
     if (result != null && result.getDetails() != null) {
-      LOGGER.info(result.getDetails());
+      logger.info(result.getDetails());
     }
   }
diff --git a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
--- a/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
+++ b/src/test/java/com/github/searls/jasmine/format/JasmineResultLoggerTest.java
@@ -22,73 +22,50 @@
 import com.github.searls.jasmine.model.JasmineResult;
-import org.assertj.core.api.Assertions;
-import org.junit.jupiter.api.AfterEach;
+import org.junit.jupiter.api.BeforeEach;
 import org.junit.jupiter.api.Test;
 import org.junit.jupiter.api.extension.ExtendWith;
-import org.mockito.InjectMocks;
 import org.mockito.Mock;
 import org.mockito.junit.jupiter.MockitoExtension;
-import uk.org.lidalia.slf4jtest.LoggingEvent;
-import uk.org.lidalia.slf4jtest.TestLogger;
-import uk.org.lidalia.slf4jtest.TestLoggerFactory;
+import org.slf4j.Logger;
 
-import javax.annotation.Nullable;
-import java.util.List;
-import java.util.function.Function;
-import java.util.stream.Collectors;
-
+import static org.mockito.Mockito.verify;
 import static org.mockito.Mockito.when;
 
 @ExtendWith(MockitoExtension.class)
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
+  @Mock
+  private Logger logger;
 
   @Mock
   private JasmineResult jasmineResult;
 
-  @InjectMocks
-  private JasmineResultLogger subject = new JasmineResultLogger();
+  private JasmineResultLogger subject;
 
-  @AfterEach
-  public void clearLoggers() {
-    TestLoggerFactory.clear();
+  @BeforeEach
+  public void setUp() {
+    subject = new JasmineResultLogger(logger);
   }
 
   @Test
   public void shouldLogHeader() {
     subject.log(jasmineResult);
     assertMessage(JasmineResultLogger.HEADER);
   }
 
   @Test
   public void shouldLogDetails() {
     