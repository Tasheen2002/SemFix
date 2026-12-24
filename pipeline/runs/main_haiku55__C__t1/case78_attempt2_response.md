The breakage comes from slf4j-api 2.x, which no longer loads the 1.7-style `StaticLoggerBinder` that `uk.org.lidalia:slf4j-test:1.2.0` provides, so the test logger never receives events. This patch adds a test-only SLF4J 2.x `SLF4JServiceProvider` that returns `TestLoggerFactory` loggers, so the existing test code and its assertions stay unchanged. The provider is registered through `META-INF/services`. I have not compiled or run this; it assumes `TestLoggerFactory.getTestLogger(String)` exists in slf4j-test 1.2.0.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/slf4j/TestSlf4jServiceProvider.java b/src/test/java/com/github/searls/jasmine/slf4j/TestSlf4jServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/slf4j/TestSlf4jServiceProvider.java
@@ -0,0 +1,25 @@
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
+public class TestSlf4jServiceProvider implements SLF4JServiceProvider {
+  private final ILoggerFactory loggerFactory = name -> TestLoggerFactory.getTestLogger(name);
+  private final IMarkerFactory markerFactory = new BasicMarkerFactory();
+  private final MDCAdapter mdcAdapter = new NOPMDCAdapter();
+
+  @Override
+  public void initialize() {}
+
+  @Override
+  public ILoggerFactory getLoggerFactory() { return loggerFactory; }
+
+  @Override
+  public IMarkerFactory getMarkerFactory() { return markerFactory; }
+
+  @Override
+  public MDCAdapter getMDCAdapter() { return mdcAdapter; }
+
+  @Override
+  public String getRequestedApiVersion() { return "2.0.99"; }
+}
diff --git a/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
new file mode 100644
--- /dev/null
+++ b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
@@ -0,0 +1 @@
+com.github.searls.jasmine.slf4j.TestSlf4jServiceProvider
```