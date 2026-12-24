slf4j-test 1.2.0 only ships an SLF4J 1.7 binder (`StaticLoggerBinder`), which SLF4J 2.x ignores, so the test logger never receives events. I'm replacing it with logback-classic 1.4.5, which provides an SLF4J 2 binder, and capturing the logs with a logback `ListAppender`. The slf4j-test dependency stays in the pom so other test classes that may use it keep compiling.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -183,6 +183,12 @@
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
@@ -22,11 +22,13 @@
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
@@ -44,9 +46,10 @@
-  private static final Function<LoggingEvent, String> EVENT_MESSAGE_FUNCTION = new Function<LoggingEvent, String>() {
+  private static final Function<ILoggingEvent, String> EVENT_MESSAGE_FUNCTION = new Function<ILoggingEvent, String>() {
     @Nullable
     @Override
-    public String apply(@Nullable LoggingEvent loggingEvent) {
+    public String apply(@Nullable ILoggingEvent loggingEvent) {
       return loggingEvent != null ? loggingEvent.getMessage() : null;
     }
   };
 
-  private TestLogger logger = TestLoggerFactory.getTestLogger(JasmineResultLogger.class);
+  private final ListAppender<ILoggingEvent> appender = new ListAppender<>();
+  private Logger logger;
 
@@ -60,4 +63,13 @@
-  @AfterEach
-  public void clearLoggers() {
-    TestLoggerFactory.clear();
-  }
+  @BeforeEach
+  public void attachAppender() {
+    logger = (Logger) LoggerFactory.getLogger(JasmineResultLogger.class);
+    appender.start();
+    logger.addAppender(appender);
+  }
+
+  @AfterEach
+  public void clearLoggers() {
+    logger.detachAppender(appender);
+    appender.stop();
+    appender.list.clear();
+  }
EOF
```