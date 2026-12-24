slf4j-api 2.0 discovers logging backends through `SLF4JServiceProvider` instead of the legacy `StaticLoggerBinder`. The only backend on the test classpath is slf4j-test 1.2.0, which ships only the 1.7 binder, so SLF4J falls back to a no-op logger and the test's log assertions fail. The fix adds a test-only 2.x provider that delegates to `TestLoggerFactory`, so the existing test can capture events without changes. The slf4j-api upgrade is kept.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/slf4j/TestLoggerServiceProvider.java b/src/test/java/com/github/searls/jasmine/slf4j/TestLoggerServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/slf4j/TestLoggerServiceProvider.java
@@ -0,0 +1,47 @@
+package com.github.searls.jasmine.slf4j;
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
+ * Test-only SLF4J 2.x provider that routes logging into slf4j-test,
+ * which only ships a legacy 1.7 binding.
+ */
+public class TestLoggerServiceProvider implements SLF4JServiceProvider {
+
+  private ILoggerFactory loggerFactory;
+  private IMarkerFactory markerFactory;
+  private MDCAdapter mdcAdapter;
+
+  @Override
+  public void initialize() {
+    loggerFactory = name -> TestLoggerFactory.getTestLogger(name);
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
+}
diff --git a/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
new file mode 100644
--- /dev/null
+++ b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
@@ -0,0 +1 @@
+com.github.searls.jasmine.slf4j.TestLoggerServiceProvider
```