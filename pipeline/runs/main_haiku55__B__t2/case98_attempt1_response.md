Mockito 5 defaults to the inline mock maker, which changes how mocked methods behave. In `CompositeGeneratorTest`, the `first` generator mock returns an empty list from `shrink` instead of the stubbed `[3, 6]`. The fix restores the pre-5 subclass mock maker for the core module's tests, as in the knowledge-base case. The dependency stays at 5.2.0.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```