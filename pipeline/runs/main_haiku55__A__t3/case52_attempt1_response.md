Mockito 5 uses the inline mock maker by default, and Mockito 4 used the subclass mock maker. The inline maker also intercepts `final` methods on mocks. In `CompositeGeneratorTest`, `first` is a mock whose `shrink` method is presumably `final`, so the call that the composite makes to `first.shrink(...)` returns Mockito's default empty list instead of reaching the stubbed `doShrink`. I haven't seen `Generator` or `CompositeGenerator`, so this is inferred from the symptom rather than confirmed. Selecting the subclass mock maker for the core test module restores the mocking behavior the tests were written against. This keeps Mockito at 5.4.0 and leaves the test code unchanged.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```