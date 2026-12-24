The Mockito 5 default mock maker is inline, which intercepts final and static methods and changes how the mocked `SourceOfRandomness` and `Generator` behave during `CompositeGenerator.shrink`. The shrink call then returns an empty list instead of the stubbed `[3, 6]`. Restoring the pre-5 subclass mock maker for the test sources puts back the behavior these tests were written against. Mockito stays at 5.4.0.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```