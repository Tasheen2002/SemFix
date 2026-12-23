The updated `slf4j-api` 2.0.2 ignores SLF4J 1.7 bindings. `slf4j-mock` 2.2.0 only provides a `StaticLoggerBinder`, so `LoggerFactory` falls back to `NOPLogger`, and the mock engine's cast to `ProxyMock` fails. This patch adds a test-only `SLF4JServiceProvider` that delegates to the existing `StaticLoggerBinder` from `slf4j-mock`. The logger factory and `ProxyMock` loggers stay the same, so the test assertions are unchanged. The `slf4j-api` version stays at 2.0.2, and no existing test is modified.

```diff
diff --git a/src/test/java/org/simplify4u/plugins/sign/Slf4jMockServiceProvider.java b/src/test/java/org/simplify4u/plugins/sign/Slf4jMockServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/org/simplify4u/plugins/sign/Slf4jMockServiceProvider.java
@@ -0,0 +1,43 @@
+package org.simplify4u.plugins.sign;
+
+import org.slf4j.ILoggerFactory;
+import org.slf4j.IMarkerFactory;
+import org.slf4j.helpers.BasicMarkerFactory;
+import org.slf4j.helpers.BasicMDCAdapter;
+import org.slf4j.impl.StaticLoggerBinder;
+import org.slf4j.spi.MDCAdapter;
+import org.slf4j.spi.SLF4JServiceProvider;
+
+/**
+ * Bridges the SLF4J 1.7 binding provided by slf4j-mock to the SLF4J 2 provider API,
+ * so that slf4j-api 2.x uses the slf4j-mock logger factory in tests.
+ */
+public class Slf4jMockServiceProvider implements SLF4JServiceProvider {
+
+    private final IMarkerFactory markerFactory = new BasicMarkerFactory();
+    private final MDCAdapter mdcAdapter = new BasicMDCAdapter();
+
+    @Override
+    public ILoggerFactory getLoggerFactory() {
+        return StaticLoggerBinder.getSingleton().getLoggerFactory();
+    }
+
+    @Override
+    public IMarkerFactory getMarkerFactory() {
+        return markerFactory;
+    }
+
+    @Override
+    public MDCAdapter getMDCAdapter() {
+        return mdcAdapter;
+    }
+
+    @Override
+    public String getRequestedApiVersion() {
+        return "2.0.99";
+    }
+
+    @Override
+    public void initialize() {
+        // binding is delegated to slf4j-mock, nothing to initialize
+    }
+}
diff --git a/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
new file mode 100644
--- /dev/null
+++ b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
@@ -0,0 +1 @@
+org.simplify4u.plugins.sign.Slf4jMockServiceProvider
```