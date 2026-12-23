The failing test mocks `SourceOfRandomness` and stubs `random.nextInt(9)`, so `CompositeGenerator.shrink` picks a component differently under Mockito 5. Mockito 5 switched the default mock maker to the inline one, which also intercepts final methods, so the stubbed interactions no longer line up with what the code calls. The knowledge-base case shows the same symptom and fixes it by restoring the subclass mock maker. I'm applying that to the core module, where the failing test lives. The updated Mockito dependency stays in place.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```