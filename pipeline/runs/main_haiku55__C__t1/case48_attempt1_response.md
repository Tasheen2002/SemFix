The dependency bump to slf4j-api 2.0.6 changed how bindings are discovered. SLF4J 2.x uses `SLF4JServiceProvider` via ServiceLoader and ignores the 1.7-style `StaticLoggerBinder` that `slf4j-test` 1.2.0 ships, so the test logger never receives events and falls back to NOP. The fix is a test-scope provider that wraps the existing `slf4j-test` logger factory and is registered through `META-INF/services`. The dependency stays at 2.0.6 and no test assertions change.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/testsupport/LidaliaSlf4jServiceProvider.java b/src/test/java/com/github/searls/jasmine/testsupport/LidaliaSlf4jServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/testsupport/LidaliaSlf4jServiceProvider.java
@@ -0,0 +1,40 @@
+package com.github.searls.jasmine.testsupport;
+
+import org.slf4j.ILoggerFactory;
+import org.slf4j.IMarkerFactory;
+import org.slf4j.helpers.BasicMDCAdapter;
+import org.slf4j.helpers.BasicMarkerFactory;
+import org.slf4j.impl.StaticLoggerBinder;
+import org.slf4j.spi.MDCAdapter;
+import org.slf4j.spi.SLF4JServiceProvider;
+
+public class LidaliaSlf4jServiceProvider implements SLF4JServiceProvider {
+  private ILoggerFactory loggerFactory;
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
+    loggerFactory = StaticLoggerBinder.getSingleton().getLoggerFactory();
+  }
+}
diff --git a/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
new file mode 100644
--- /dev/null
+++ b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
@@ -0,0 +1 @@
+com.github.searls.jasmine.testsupport.LidaliaSlf4jServiceProvider
```