The `slf4j-test` 1.2.0 binding targets the SLF4J 1.x `StaticLoggerBinder` API, which SLF4J 2.x ignores, so the test logger is never wired in and the log assertions fail. This patch adds a test-scope SLF4J 2 service provider that returns loggers from `TestLoggerFactory`, so the existing tests keep capturing events. The previous patch's provider file was truncated, so this version is a complete file.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/slf4j/TestSlf4jServiceProvider.java b/src/test/java/com/github/searls/jasmine/slf4j/TestSlf4jServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/slf4j/TestSlf4jServiceProvider.java
@@ -0,0 +1,43 @@
+package com.github.searls.jasmine.slf4j;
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
+ * Test-only SLF4J 2.x provider that delegates to slf4j-test so that
+ * TestLoggerFactory.getTestLogger(...) sees the same logging events.
+ */
+public class TestSlf4jServiceProvider implements SLF4JServiceProvider {
+
+  private final IMarkerFactory markerFactory = new BasicMarkerFactory();
+  private final MDCAdapter mdcAdapter = new BasicMDCAdapter();
+
+  @Override
+  public ILoggerFactory getLoggerFactory() {
+    return name -> TestLoggerFactory.getTestLogger(name);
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
+com.github.searls.jasmine.slf4j.TestSlf4jServiceProvider
```