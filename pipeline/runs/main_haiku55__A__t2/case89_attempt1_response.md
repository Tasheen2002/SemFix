Mockito 5 uses the inline mock maker by default, while 4.x used the subclass mock maker. The inline maker also intercepts final and other non-virtual methods on `SourceOfRandomness` and the other mocked types. That changes what `CompositeGenerator.shrink` sees when it calls the stubbed `random.nextInt(9)` and the component generators, so the composite ends up with no shrink candidates and returns `[]`. I can't see `CompositeGenerator` or `SourceOfRandomness`, so this is an inference from the failure. The fix is to select the subclass mock maker through Mockito's standard `mockito-extensions` configuration, which restores the 4.x mocking semantics the tests were written against. The dependency stays at 5.3.1.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```