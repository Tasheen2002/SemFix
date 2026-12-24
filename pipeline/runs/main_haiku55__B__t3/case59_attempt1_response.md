The failure comes from `uk.org.lidalia:slf4j-test:1.2.0`, which only ships an SLF4J 1.x `StaticLoggerBinder`. SLF4J 2.x ignores that binding and falls back to NOP, so `JasmineResultLogger` records no events and the assertions fail. No SLF4J 2 release of slf4j-test exists, so I added a test-scoped SLF4J 2 service provider that hands out slf4j-test's `TestLogger` instances. The test keeps its existing assertions, and the production code and dependency versions are unchanged.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/logging/TestLoggerServiceProvider.java b/src/test/java/com/github/searls/jasmine/logging/TestLoggerServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/logging/TestLoggerServiceProvider.java
@@ -0,0 +1,36 @@
+package com.github.searls.jasmine.logging;
+
+import org.slf4j.ILoggerFactory;
+import org.slf4j.IMarkerFactory;
+import org.slf4j.helpers.BasicMarkerFactory;
+import org.slf4j.spi.SLF4JServiceProvider;
+import uk.org.lidalia.slf4jtest.TestLoggerFactory;
+
+/**
+ * SLF4J 2.x service provider that delegates to slf4j-test's TestLoggerFactory,
+ * so that tests can keep asserting on logged events after slf4j-api was upgraded.
+ */
+public class TestLoggerServiceProvider implements SLF4JServiceProvider {
+
+  private final ILoggerFactory loggerFactory = name -> TestLoggerFactory.getTestLogger(name);
+  private final IMarkerFactory markerFactory = new BasicMarkerFactory();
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
+com.github.searls.jasmine.logging.TestLoggerServiceProvider
```