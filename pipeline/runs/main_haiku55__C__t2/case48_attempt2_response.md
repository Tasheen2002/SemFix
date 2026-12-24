The slf4j-test 1.2.0 library only registers its logger through the SLF4J 1.x `StaticLoggerBinder`, which SLF4J 2.x ignores, so the tests fall back to a no-op logger and `TestLoggerFactory` never records events. This patch adds a small SLF4J 2 service provider in test sources that delegates to slf4j-test's `TestLoggerFactory`, and registers it via `META-INF/services`. The dependency stays at 2.0.6 and the tests are unchanged.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/logging/TestSlf4jServiceProvider.java b/src/test/java/com/github/searls/jasmine/logging/TestSlf4jServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/logging/TestSlf4jServiceProvider.java
@@ -0,0 +1,45 @@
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
+public class TestSlf4jServiceProvider implements SLF4JServiceProvider {
+
+  private final ILoggerFactory loggerFactory = name -> TestLoggerFactory.getTestLogger(name);
+  private final IMarkerFactory markerFactory = new BasicMarkerFactory();
+  private final MDCAdapter mdcAdapter = new NOPMDCAdapter();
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
+com.github.searls.jasmine.logging.TestSlf4jServiceProvider
```