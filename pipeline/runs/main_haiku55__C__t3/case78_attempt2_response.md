The failure comes from a binding mismatch. `slf4j-test` 1.2.0 only ships an SLF4J 1.7 `StaticLoggerBinder`, which SLF4J 2.x ignores, so the API falls back to a no-op logger and the test's captured-log assertions fail. Since the dependency must stay at 2.0.2, I'm adding a test-only SLF4J 2.x service provider. It routes loggers to `TestLoggerFactory`, so the existing `slf4j-test` assertions capture events again. The production code and the pom are unchanged.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/format/TestSlf4jServiceProvider.java b/src/test/java/com/github/searls/jasmine/format/TestSlf4jServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/format/TestSlf4jServiceProvider.java
@@ -0,0 +1,60 @@
+package com.github.searls.jasmine.format;
+
+import org.slf4j.ILoggerFactory;
+import org.slf4j.IMarkerFactory;
+import org.slf4j.Logger;
+import org.slf4j.helpers.BasicMarkerFactory;
+import org.slf4j.helpers.NOPMDCAdapter;
+import org.slf4j.spi.MDCAdapter;
+import org.slf4j.spi.SLF4JServiceProvider;
+import uk.org.lidalia.slf4jtest.TestLoggerFactory;
+
+/**
+ * Test-only SLF4J 2.x provider that delegates to slf4j-test (1.2.0 only ships an SLF4J 1.7 binding)
+ * so that TestLoggerFactory captures log events again.
+ */
+public class TestSlf4jServiceProvider implements SLF4JServiceProvider {
+
+  private ILoggerFactory loggerFactory;
+  private IMarkerFactory markerFactory;
+  private MDCAdapter mdcAdapter;
+
+  @Override
+  public void initialize() {
+    loggerFactory = new TestLoggerDelegatingFactory();
+    markerFactory = new BasicMarkerFactory();
+    mdcAdapter = new NOPMDCAdapter();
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
+
+  private static class TestLoggerDelegatingFactory implements ILoggerFactory {
+    @Override
+    public Logger getLogger(String name) {
+      try {
+        Class<?> type = Class.forName(name, false, TestSlf4jServiceProvider.class.getClassLoader());
+        return TestLoggerFactory.getTestLogger(type);
+      } catch (ClassNotFoundException e) {
+        return TestLoggerFactory.getTestLogger(TestSlf4jServiceProvider.class);
+      }
+    }
+  }
+}
diff --git a/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
new file mode 100644
--- /dev/null
+++ b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
@@ -0,0 +1 @@
+com.github.searls.jasmine.format.TestSlf4jServiceProvider
```