slf4j-test 1.2.0 only ships a 1.7-style `StaticLoggerBinder`, which slf4j-api 2.0 ignores, so SLF4J falls back to the no-op logger and the tests see no events. I'm adding a small test-only SLF4J 2.x service provider that routes loggers to the existing `TestLoggerFactory`. Tests and assertions stay as they are, and the dependency stays at 2.0.2. This assumes `TestLoggerFactory.getTestLogger(String)` exists in slf4j-test 1.2.0, which I haven't verified against the jar.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/slf4j/TestLoggerServiceProvider.java b/src/test/java/com/github/searls/jasmine/slf4j/TestLoggerServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/slf4j/TestLoggerServiceProvider.java
@@ -0,0 +1,50 @@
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
+ * Test-only SLF4J 2.x service provider that routes all loggers to slf4j-test's
+ * TestLoggerFactory, so tests can keep inspecting logging events.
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
+    // nothing to do; all state is created eagerly
+  }
+}
diff --git a/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
new file mode 100644
--- /dev/null
+++ b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
@@ -0,0 +1 @@
+com.github.searls.jasmine.slf4j.TestLoggerServiceProvider
```