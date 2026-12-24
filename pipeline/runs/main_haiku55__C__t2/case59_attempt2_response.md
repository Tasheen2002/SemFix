The failure is an SLF4J binding problem, not a logging-output change. `slf4j-test` 1.2.0 only ships a 1.7-style `StaticLoggerBinder`, which SLF4J 2.x ignores. With no provider found, SLF4J falls back to the NOP logger, so `TestLoggerFactory` captures nothing. I added a test-scope SLF4J 2 `SLF4JServiceProvider` that hands out the `slf4j-test` logger factory, so the test's log capture works again. The dependency versions and test assertions are unchanged.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/logging/TestLoggerServiceProvider.java b/src/test/java/com/github/searls/jasmine/logging/TestLoggerServiceProvider.java
new file mode 100644
--- /dev/null
+++ b/src/test/java/com/github/searls/jasmine/logging/TestLoggerServiceProvider.java
@@ -0,0 +1,44 @@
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
+import org.slf4j.helpers.BasicMarkerFactory;
+import org.slf4j.spi.SLF4JServiceProvider;
+import uk.org.lidalia.slf4jtest.TestLoggerFactory;
+
+/**
+ * Test-only SLF4J 2.x service provider that bridges to slf4j-test (which only supports SLF4J 1.7).
+ */
+public class TestLoggerServiceProvider implements SLF4JServiceProvider {
+
+  private ILoggerFactory loggerFactory;
+  private IMarkerFactory markerFactory;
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
+    this.loggerFactory = TestLoggerFactory.getInstance();
+    this.markerFactory = new BasicMarkerFactory();
+  }
+}
diff --git a/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
new file mode 100644
--- /dev/null
+++ b/src/test/resources/META-INF/services/org.slf4j.spi.SLF4JServiceProvider
@@ -0,0 +1 @@
+com.github.searls.jasmine.logging.TestLoggerServiceProvider
```