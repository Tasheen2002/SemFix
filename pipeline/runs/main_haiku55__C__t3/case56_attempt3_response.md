The slf4j-api 2.x line discovers providers through `META-INF/services/org.slf4j.spi.SLF4JServiceProvider`, not the old `org.slf4j.impl.StaticLoggerBinder`. The `slf4j-test` 1.2.0 jar only ships the 1.x binder, so SLF4J falls back to a no-op logger and the test's `TestLogger` never receives events. The fix adds a small test-only provider that routes `LoggerFactory` lookups to `TestLoggerFactory`, registered through a services file. The dependency stays at 2.0.1 and no test is changed.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/TestSlf4jServiceProvider.java b/src/test/java/com/github/searls/jasmine/TestSlf4jServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/TestSlf4jServiceProvider.java
@@ -0,0 +1,35 @@
+package com.github.searls.jasmine;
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
+ * Test-only SLF4J 2.x provider that routes logging to slf4j-test's TestLoggerFactory,
+ * since slf4j-test 1.2.0 only ships the legacy 1.7.x StaticLoggerBinder.
+ */
+public class TestSlf4jServiceProvider implements SLF4JServiceProvider {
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
+    return "2.0.1";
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
+com.github.searls.jasmine.TestSlf4jServiceProvider
```