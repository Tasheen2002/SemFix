The failure is a provider mismatch, not a logic error. `slf4j-test` 1.2.0 supplies a 1.7-style `StaticLoggerBinder`, which SLF4J 2.x ignores. With no provider found, SLF4J falls back to the NOP logger, so the test logger captures nothing. The patch adds a test-only SLF4J 2.x `SLF4JServiceProvider` that delegates to `slf4j-test`'s `TestLoggerFactory`, and registers it via `META-INF/services`. The slf4j-api dependency stays at 2.0.2 and no existing file is changed.

I have not compiled or run this. It relies on `TestLoggerFactory.getTestLogger(String)` existing in slf4j-test 1.2.0, which I believe is correct but did not verify.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/logging/TestSlf4jServiceProvider.java b/src/test/java/com/github/searls/jasmine/logging/TestSlf4jServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/logging/TestSlf4jServiceProvider.java
@@ -0,0 +1,44 @@
+package com.github.searls.jasmine.logging;
+
+import org.slf4j.ILoggerFactory;
+import org.slf4j.IMarkerFactory;
+import org.slf4j.helpers.BasicMarkerFactory;
+import org.slf4j.helpers.NOPMDCAdapter;
+import org.slf4j.spi.MDCAdapter;
+import org.slf4j.spi.SLF4JServiceProvider;
+import uk.org.lidalia.slf4jtest.TestLoggerFactory;
+
+/**
+ * Test-only SLF4J 2.x provider that routes logging to slf4j-test's capturing loggers.
+ */
+public class TestSlf4jServiceProvider implements SLF4JServiceProvider {
+
+  private final ILoggerFactory loggerFactory = name -> TestLoggerFactory.getTestLogger(name);
+  private final IMarkerFactory markerFactory = new BasicMarkerFactory();
+  private final MDCAdapter mdcAdapter = new NOPMDCAdapter();
+
+  @Override
+  public void initialize() {
+    // nothing to initialize
+  }
+
+  @Override
+  public ILoggerFactory getLoggerFactory() {
+    return loggerFactory;
+  }
+
+  @Override
+  public IMarkerFactory getMarkerFactory() {
+    return markerFactory;
+  }
+
+  @Override
+  public MDCAdapter getMDCAdapter() {
+    return mdcAdapter;
+  }
+
+  @Override
+  public String getRequestedApiVersion() {
+    return "2.0.99";
+  }
+}
diff --git a/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
new file mode 100644
--- /dev/null
+++ b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
@@ -0,0 +1 @@
+com.github.searls.jasmine.logging.TestSlf4jServiceProvider
```