slf4j-api 2.0.x no longer uses the 1.7 `StaticLoggerBinder` discovery. The only binding on the test classpath is `slf4j-test` 1.2.0's 1.7-style binder, which SLF4J ignores, so the test logger never receives events. The fix adds a test-scope SLF4J 2.x `SLF4JServiceProvider` that delegates to `TestLoggerFactory`, registered through `META-INF/services`. The main code, the dependency versions, and the test assertions are unchanged.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/testlog/TestSlf4jServiceProvider.java b/src/test/java/com/github/searls/jasmine/testlog/TestSlf4jServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/testlog/TestSlf4jServiceProvider.java
@@ -0,0 +1,43 @@
+package com.github.searls.jasmine.testlog;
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
+ * Test-scope SLF4J 2.x provider that routes all logging to slf4j-test's TestLoggerFactory.
+ */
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
+com.github.searls.jasmine.testlog.TestSlf4jServiceProvider
```