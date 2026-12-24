Mockito 5 made the inline mock maker the default. The failing test stubs `SourceOfRandomness.nextInt(9)` and `first.doShrink(...)` on mocks, and the stubbed return value doesn't come back (the result is `[]` instead of `[3, 6]`). That is consistent with the inline mock maker changing how these mocks interact with the real code. The knowledge base case had the same Mockito 4→5 symptom and was fixed by restoring the subclass mock maker for the affected module's tests. I'm applying that to the `core` module, where `CompositeGeneratorTest` lives. The Mockito dependency stays at 5.4.0.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```