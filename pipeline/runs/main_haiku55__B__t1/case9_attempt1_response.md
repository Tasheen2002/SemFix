Mockito 5 uses the inline mock maker by default, which also intercepts final methods. In `CompositeGeneratorTest`, the stubbed `Generator` mocks no longer behave as the subclass mocks did, so `shrink` returns an empty list instead of `[3, 6]`. The fix restores the pre-5 subclass mock maker for the core module's tests with a Mockito extension resource. The dependency stays at 5.1.1.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1,1 @@
+mock-maker-subclass
```