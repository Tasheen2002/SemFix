The slf4j-test 1.2.0 jar only ships an SLF4J 1.7 binding (`org.slf4j.impl.StaticLoggerBinder`), which SLF4J 2.x ignores, so the test logger never receives events. The fix adds a test-only SLF4J 2 service provider that returns the logger factory from that same slf4j-test binder, reached reflectively so it compiles without the 1.7 API. It is registered through a `META-INF/services` entry. The main code and the test assertions are unchanged.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/logging/TestLoggerServiceProvider.java b/src/test/java/com/github/searls/jasmine/logging/TestLoggerServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/logging/TestLoggerServiceProvider.java
@@ -0,0 +1,64 @@
+package com.github.searls.jasmine.logging;
+
+import org.slf4j.ILoggerFactory;
+import org.slf4j.IMarkerFactory;
+import org.slf4j.helpers.BasicMarkerFactory;
+import org.slf4j.helpers.NOPMDCAdapter;
+import org.slf4j.spi.MDCAdapter;
+import org.slf4j.spi.SLF4JServiceProvider;
+
+/**
+ * Test-only SLF4J 2.x provider that hands out loggers from slf4j-test (uk.org.lidalia),
+ * which only ships an SLF4J 1.7 binding and would otherwise be ignored.
+ */
+public class TestLoggerServiceProvider implements SLF4JServiceProvider {
+
+  private static final String REQUESTED_API_VERSION = "2.0.99";
+
+  private ILoggerFactory loggerFactory;
+  private final IMarkerFactory markerFactory = new BasicMarkerFactory();
+  private final MDCAdapter mdcAdapter = new NOPMDCAdapter();
+
+  @Override
+  public ILoggerFactory getLoggerFactory() {
+    if (loggerFactory == null) {
+      loggerFactory = resolveTestLoggerFactory();
+    }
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
+    return REQUESTED_API_VERSION;
+  }
+
+  @Override
+  public void initialize() {
+    // loggers are resolved lazily from slf4j-test
+  }
+
+  private static ILoggerFactory resolveTestLoggerFactory() {
+    try {
+      Class<?> binderClass = Class.forName("org.slf4j.impl.StaticLoggerBinder");
+      Object binder;
+      try {
+        binder = binderClass.getField("SINGLETON").get(null);
+      } catch (NoSuchFieldException e) {
+        binder = binderClass.getMethod("getSingleton").invoke(null);
+      }
+      return (ILoggerFactory) binderClass.getMethod("getLoggerFactory").invoke(binder);
+    } catch (ReflectiveOperationException e) {
+      throw new IllegalStateException("Unable to obtain slf4j-test logger factory", e);
+    }
+  }
+}
diff --git a/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
new file mode 100644
--- /dev/null
+++ b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
@@ -0,0 +1 @@
+com.github.searls.jasmine.logging.TestLoggerServiceProvider
```