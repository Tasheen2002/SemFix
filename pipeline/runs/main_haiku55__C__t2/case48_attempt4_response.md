SLF4J 2.x discovers logging backends through `SLF4JServiceProvider` service files. `slf4j-test` 1.2.0 predates that and only ships a 1.x `StaticLoggerBinder`, so SLF4J 2.x ignores it and falls back to the no-op logger. The test's `TestLogger` then records no events. This patch keeps `slf4j-api` at 2.0.6 and `slf4j-test` on the test classpath. It adds a test-only SLF4J 2 provider that returns loggers from `TestLoggerFactory`, and registers it through a service file. The test code and assertions are unchanged.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/testsupport/TestSlf4jServiceProvider.java b/src/test/java/com/github/searls/jasmine/testsupport/TestSlf4jServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/testsupport/TestSlf4jServiceProvider.java
@@ -0,0 +1,31 @@
+package com.github.searls.jasmine.testsupport;
+
+import org.slf4j.ILoggerFactory;
+import org.slf4j.IMarkerFactory;
+import org.slf4j.helpers.BasicMarkerFactory;
+import org.slf4j.spi.SLF4JServiceProvider;
+import uk.org.lidalia.slf4jtest.TestLoggerFactory;
+
+public class TestSlf4jServiceProvider implements SLF4JServiceProvider {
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
+com.github.searls.jasmine.testsupport.TestSlf4jServiceProvider
```