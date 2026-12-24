Mockito 5 uses the inline mock maker by default, which can intercept `final` methods. `Generator.shrink` is final and delegates to `doShrink`. The test stubs `first.doShrink(...)` but calls `composite.shrink(...)`, which reaches `first.shrink(...)`. Under the inline maker that final call is intercepted and returns the default empty list, so the test gets `[]`. Under Mockito 4 the subclass maker ran the real final method, which then called the stubbed `doShrink`.

The fix is to restore the subclass mock maker for the core test sources, so final methods run as before. This is a test-resource change only. The Mockito dependency stays at 5.3.1.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```