The failure comes from `uk.org.lidalia:slf4j-test:1.2.0`. It only ships a SLF4J 1.7 `StaticLoggerBinder`, which slf4j-api 2.x ignores, so `LoggerFactory` falls back to a NOP logger and the test logger records no events. There is no SLF4J 2 release of slf4j-test, so I added a test-scope SLF4J 2 `SLF4JServiceProvider` that returns the logger factory from the existing slf4j-test binder. The tests keep their assertions and the dependency stays at 2.0.1.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/format/TestLoggerSlf4jServiceProvider.java b/src/test/java/com/github/searls/jasmine/format/TestLoggerSlf4jServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/format/TestLoggerSlf4jServiceProvider.java
@@ -0,0 +1,31 @@
+package com.github.searls.jasmine.format;
+
+import org.slf4j.ILoggerFactory;
+import org.slf4j.IMarkerFactory;
+import org.slf4j.helpers.BasicMDCAdapter;
+import org.slf4j.helpers.BasicMarkerFactory;
+import org.slf4j.impl.StaticLoggerBinder;
+import org.slf4j.spi.MDCAdapter;
+import org.slf4j.spi.SLF4JServiceProvider;
+
+/**
+ * SLF4J 2 provider for tests that delegates to the logger factory of the
+ * slf4j-test binder, so that slf4j-test's TestLoggerFactory keeps recording events.
+ */
+public class TestLoggerSlf4jServiceProvider implements SLF4JServiceProvider {
+
+  private ILoggerFactory loggerFactory;
+  private IMarkerFactory markerFactory;
+  private MDCAdapter mdcAdapter;
+
+  @Override
+  public void initialize() {
+    loggerFactory = StaticLoggerBinder.getSingleton().getLoggerFactory();
+    markerFactory = new BasicMarkerFactory();
+    mdcAdapter = new BasicMDCAdapter();
+  }
+
+  @Override public ILoggerFactory getLoggerFactory() { return loggerFactory; }
+  @Override public IMarkerFactory getMarkerFactory() { return markerFactory; }
+  @Override public MDCAdapter getMDCAdapter() { return mdcAdapter; }
+  @Override public String getRequestedApiVersion() { return "2.0.99"; }
+}
diff --git a/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
new file mode 100644
--- /dev/null
+++ b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
@@ -0,0 +1 @@
+com.github.searls.jasmine.format.TestLoggerSlf4jServiceProvider
```