The compile error means the test-support service provider `TestSlf4jServiceProvider` implements `org.slf4j.spi.SLF4JServiceProvider`. In SLF4J 2.x that interface declares `getMDCAdapter()`, which the class doesn't implement. The fix is to add that method, returning a no-op MDC adapter. I couldn't see that file's contents, so the hunk below is inferred from its declared line and may not apply cleanly.

```diff
diff --git a/src/test/java/com/github/searls/jasmine/testsupport/TestSlf4jServiceProvider.java b/src/test/java/com/github/searls/jasmine/testsupport/TestSlf4jServiceProvider.java
--- a/src/test/java/com/github/searls/jasmine/testsupport/TestSlf4jServiceProvider.java
+++ b/src/test/java/com/github/searls/jasmine/testsupport/TestSlf4jServiceProvider.java
@@ -9,1 +9,7 @@
-public class TestSlf4jServiceProvider implements SLF4JServiceProvider {
+public class TestSlf4jServiceProvider implements SLF4JServiceProvider {
+
+  @Override
+  public org.slf4j.spi.MDCAdapter getMDCAdapter() {
+    return new org.slf4j.helpers.NOPMDCAdapter();
+  }
+
```