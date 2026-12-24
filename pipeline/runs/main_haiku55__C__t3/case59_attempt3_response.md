The `slf4j-test` 1.2.0 test dependency only ships an SLF4J 1.7 `StaticLoggerBinder`, which SLF4J 2.x ignores. With no provider found, SLF4J falls back to a NOP logger, so the test's `TestLogger` never receives events. The fix adds a small test-scope `SLF4JServiceProvider` that hands out the `slf4j-test` logger factory, registered through `META-INF/services`. The `slf4j-api` 2.0.3 dependency is unchanged.

This patch assumes `TestLoggerFactory` has a public no-arg constructor and implements `ILoggerFactory`. I haven't verified that against the `slf4j-test` 1.2.0 jar, so compilation is the main risk.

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
+public class TestSlf4jServiceProvider implements SLF4JServiceProvider {
+
+  private ILoggerFactory loggerFactory;
+  private IMarkerFactory markerFactory;
+  private MDCAdapter mdcAdapter;
+
+  @Override
+  public void initialize() {
+    loggerFactory = new TestLoggerFactory();
+    markerFactory = new BasicMarkerFactory();
+    mdcAdapter = new BasicMDCAdapter();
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
+com.github.searls.jasmine.slf4j.TestSlf4jServiceProvider
```