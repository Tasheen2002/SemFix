Mockito 5 uses the inline mock maker by default, which also intercepts `final` methods. `CompositeGenerator.doShrink` calls `choice.shrink(...)`, and `Generator.shrink` is final, so on the mocked `first` generator it returns the default empty list instead of delegating to the stubbed `doShrink`. Restoring the subclass mock maker, which was Mockito 4's default, for the core test sources brings back the behavior the test was written against. The dependency stays at 5.4.0.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```