Mockito 5 uses the inline mock maker by default, which also intercepts `final` methods. `CompositeGenerator.shrink` calls the `Generator`'s `final` `shrink` method on the mock, so the mock returns an empty list instead of running the real logic that delegates to the stubbed `doShrink`. Switching the core module's tests back to the subclass mock maker restores the Mockito 4 behavior while keeping `mockito-core` at 5.4.0.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```