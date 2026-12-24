The failure comes from `slf4j-test` 1.2.0. It binds through the SLF4J 1.7 `StaticLoggerBinder`, which slf4j-api 2.x ignores, so the logger falls back to NOP and the test logger captures nothing. I kept slf4j-api at 2.0.6 and added a test-only SLF4J 2 service provider that hands out `slf4j-test`'s `TestLogger` instances. The test's `TestLoggerFactory.getTestLogger(...)` assertions then see the logs again.

I have not compiled or run this. It assumes `TestLoggerFactory.getTestLogger(String)` exists in `slf4j-test` 1.2.0, and that Maven's default `src/test/resources` is in use.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/logging/TestSlf4jServiceProvider.java b/src/test/java/com/github/searls/jasmine/logging/TestSlf4jServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/logging/TestSlf4jServiceProvider.java
@@ -0,0 +1,53 @@
+/*-
+ * #%L
+ * jasmine-maven-plugin
+ * %%
+ * Copyright (C) 2010 - 2017 Justin Searls
+ * %%
+ * Licensed under the Apache License, Version 2.0 (the "License");
+ * you may not use this file except in compliance with the License.
+ * You may obtain a copy of the License at
+ *
+ *      http://www.apache.org/licenses/LICENSE-2.0
+ *
+ * Unless required by applicable law or agreed to in writing, software
+ * distributed under the License is distributed on an "AS IS" BASIS,
+ * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
+ * See the License for the specific language governing permissions and
+ * limitations under the License.
+ * #L%
+ */
+package com.github.searls.jasmine.logging;
+
+import org.slf4j.ILoggerFactory;
+import org.slf4j.IMarkerFactory;
+import org.slf4j.helpers.BasicMDCAdapter;
+import org.slf4j.helpers.BasicMarkerFactory;
+import org.slf4j.spi.MDCAdapter;
+import org.slf4j.spi.SLF4JServiceProvider;
+import uk.org.lidalia.slf4jtest.TestLoggerFactory;
+
+/**
+ * Test-only SLF4J 2.x service provider that routes logger creation to slf4j-test's
+ * TestLoggerFactory, so tests can capture log events again after slf4j-api was upgraded.
+ */
+public class TestSlf4jServiceProvider implements SLF4JServiceProvider {
+
+  private ILoggerFactory loggerFactory;
+  private IMarkerFactory markerFactory;
+  private MDCAdapter mdcAdapter;
+
+  @Override
+  public void initialize() {
+    loggerFactory = name -> TestLoggerFactory.getTestLogger(name);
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
+com.github.searls.jasmine.logging.TestSlf4jServiceProvider
```