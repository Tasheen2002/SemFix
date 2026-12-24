The `slf4j-test` 1.2.0 library only ships an SLF4J 1.x `StaticLoggerBinder`. SLF4J 2.x ignores that binding, so `LoggerFactory` falls back to a no-op logger and the test's log assertions fail. Upgrading slf4j-api back to 1.7 is not allowed, and no SLF4J 2-compatible release of `slf4j-test` is available. The fix is a small test-scope SLF4J 2 provider that delegates to `TestLoggerFactory`, registered through `ServiceLoader`. The existing test code stays unchanged, and loggers created through `LoggerFactory` are captured the same way they were before.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/test/TestLoggerServiceProvider.java b/src/test/java/com/github/searls/jasmine/test/TestLoggerServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/test/TestLoggerServiceProvider.java
@@ -0,0 +1,44 @@
+package com.github.searls.jasmine.test;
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
+ * Bridges SLF4J 2.x to slf4j-test (which only ships an SLF4J 1.x binding),
+ * so that loggers created through LoggerFactory are captured by TestLoggerFactory.
+ */
+public class TestLoggerServiceProvider implements SLF4JServiceProvider {
+
+  private final ILoggerFactory loggerFactory = name -> TestLoggerFactory.getTestLogger(name);
+  private final IMarkerFactory markerFactory = new BasicMarkerFactory();
+  private final MDCAdapter mdcAdapter = new BasicMDCAdapter();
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
+
+  @Override
+  public void initialize() {
+  }
+}
diff --git a/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
new file mode 100644
--- /dev/null
+++ b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
@@ -0,0 +1 @@
+com.github.searls.jasmine.test.TestLoggerServiceProvider
```