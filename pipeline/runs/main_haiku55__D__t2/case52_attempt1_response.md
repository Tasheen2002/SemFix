Mockito 5 uses the inline mock maker by default. Under it, final methods on mocked objects are intercepted and return defaults instead of running real code. The shrink test's `SourceOfRandomness` mock is affected, so `shrink` returns an empty list instead of `[3, 6]`. I'm restoring the subclass mock maker that Mockito 4.11 used by default, for the core module's tests only. That keeps the dependency at 5.4.0 and leaves the other tests' mocking behavior unchanged.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```