The failing assertion is in `CompositeGeneratorTest.shrinkingChoosesAComponentCapableOfShrinkingTheValue`. Mockito 5 switched the default mock maker to the inline one. Under inline mocking, the `SourceOfRandomness` mock behaves differently from the subclass mock the test was written against, so `composite.shrink` returns an empty list instead of `[3, 6]`. The fix is to restore the subclass mock maker for the core module's tests, as in the knowledge-base case. This keeps Mockito 5.4.0 and changes only the mock maker configuration.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1,1 @@
+mock-maker-subclass
```