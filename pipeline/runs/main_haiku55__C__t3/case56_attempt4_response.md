The failure is caused by `slf4j-test` 1.2.0, which only supplies the SLF4J 1.7 `StaticLoggerBinder`. SLF4J 2.x ignores that binding, so the test logger never receives events. This patch adds a test-scoped `SLF4JServiceProvider` that routes SLF4J 2 logger lookups to `slf4j-test`'s `TestLoggerFactory`, registered through a service file. The dependency stays at 2.0.1. The previous attempt's provider file was truncated, so this version is written out in full.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/TestSlf4jServiceProvider.java b/src/test/java/com/github/searls/jasmine/TestSlf4jServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/TestSlf4jServiceProvider.java
@@ -0,0 +1,39 @@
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
+public class TestSlf4jServiceProvider implements SLF4JServiceProvider {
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
+  }
+}
diff --git a/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
new file mode 100644
--- /dev/null
+++ b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
@@ -0,0 +1 @@
+com.github.searls.jasmine.TestSlf4jServiceProvider
```