The slf4j-api 2.x line discovers providers through `META-INF/services/org.slf4j.spi.SLF4JServiceProvider`, not the 1.x `StaticLoggerBinder`. The `slf4j-test` 1.2.0 jar only ships the 1.x binding, so it is ignored and SLF4J falls back to the NOP logger. Nothing reaches `TestLoggerFactory`, and the log-assertion tests fail.

The fix is a small test-scoped 2.x service provider that hands SLF4J the existing `slf4j-test` `TestLoggerFactory`. The dependency stays at 2.0.1, and the test code is unchanged. I haven't compiled or run this, and it depends on `slf4j-test` 1.2.0 exposing a public `TestLoggerFactory` constructor with its loggers held in static state, which matches how the test already calls its static methods.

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
+import org.slf4j.helpers.BasicMDCAdapter;
+import org.slf4j.helpers.BasicMarkerFactory;
+import org.slf4j.spi.MDCAdapter;
+import org.slf4j.spi.SLF4JServiceProvider;
+import uk.org.lidalia.slf4jtest.TestLoggerFactory;
+
+/**
+ * Bridges slf4j-test (which only ships a SLF4J 1.x binding) to the SLF4J 2.x
+ * service provider mechanism so that log events remain capturable in tests.
+ */
+public class TestSlf4jServiceProvider implements SLF4JServiceProvider {
+
+  private ILoggerFactory loggerFactory;
+  private IMarkerFactory markerFactory;
+  private MDCAdapter mdcAdapter;
+
+  @Override
+  public void initialize() {
+    loggerFactory = new TestLoggerFactory();
+    markerFactory = new BasicMarkerFactory();
+    mdcAdapter = new BasicMDCAdapter();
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