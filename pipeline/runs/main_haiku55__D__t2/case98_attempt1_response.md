Mockito 5 makes the inline mock maker the default. Under inline mocking, the `CompositeGenerator` test's mocked `Generator` no longer behaves as it did under 4.11, so `shrink` returns an empty list instead of `[3, 6]`. Restoring the subclass mock maker, which was the default before the update, brings back the earlier behavior. The mockito-core dependency stays at 5.2.0. This follows the validated fix from the knowledge base, applied to the `core` module where the failing test lives.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```