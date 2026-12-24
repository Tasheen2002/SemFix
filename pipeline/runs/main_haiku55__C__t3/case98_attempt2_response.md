Mockito 5 defaults to the inline mock maker, which can also intercept `final` methods. `CompositeGenerator.doShrink` calls `choice.shrink(...)`, and `Generator.shrink` is a final method (inferred from the failure; the `Generator` source wasn't provided). The test stubs only `doShrink` on the mock, so the mocked `shrink` returns the default empty list. Under Mockito 4.11's default subclass mock maker, final methods were not intercepted, so the real `shrink` ran and delegated to the stubbed `doShrink`. The fix restores the subclass mock maker for the core test sources. This keeps the Mockito 5 dependency and leaves the test code unchanged.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```