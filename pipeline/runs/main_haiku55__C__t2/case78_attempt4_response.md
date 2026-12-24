The failure comes from `uk.org.lidalia:slf4j-test:1.2.0`, which registers its test logger through the SLF4J 1.7 `org.slf4j.impl.StaticLoggerBinder`. SLF4J 2.x ignores that binding and finds no provider, so `JasmineResultLogger` logs to a NOP logger and the test's `TestLogger` never receives events. The fix is a test-scope SLF4J 2 `SLF4JServiceProvider` that delegates to the existing `slf4j-test` binder, registered through `META-INF/services`. The slf4j-api dependency stays at 2.0.2 and the test code is unchanged.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/logging/TestSlf4jServiceProvider.java b/src/test/java/com/github/searls/jasmine/logging/TestSlf4jServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/logging/TestSlf4jServiceProvider.java
@@ -0,0 +1,57 @@
+package com.github.searls.jasmine.logging;
+
+import org.slf4j.ILoggerFactory;
+import org.slf4j.IMarkerFactory;
+import org.slf4j.helpers.BasicMarkerFactory;
+import org.slf4j.helpers.NOPMDCAdapter;
+import org.slf4j.impl.StaticLoggerBinder;
+import org.slf4j.spi.MDCAdapter;
+import org.slf4j.spi.SLF4JServiceProvider;
+
+/**
+ * Test-only SLF4J 2.x service provider. It delegates to the logger factory of the
+ * slf4j-test (uk.org.lidalia) 1.x binder so that test loggers keep capturing events.
+ */
+public class TestSlf4jServiceProvider implements SLF4JServiceProvider {
+
+  private final ILoggerFactory loggerFactory = StaticLoggerBinder.getSingleton().getLoggerFactory();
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
+    // loggerFactory, markerFactory and mdcAdapter are created eagerly above
+  }
+}
diff --git a/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
new file mode 100644
--- /dev/null
+++ b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
@@ -0,0 +1 @@
+com.github.searls.jasmine.logging.TestSlf4jServiceProvider
```