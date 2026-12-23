Mockito 5 defaults to the inline mock maker, which can also intercept `final` methods. In `Generator`, `shrink(...)` appears to be one of those, so the mocked `first` returns an empty list instead of running the real `shrink` that delegates to the stubbed `doShrink`. Under Mockito 4.11 the subclass maker was the default and could not override final methods, which is why the test passed before. The fix restores the subclass mock maker for the core module's tests only. The dependency stays at 5.1.1, and other core tests keep the behavior they had before the update.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```