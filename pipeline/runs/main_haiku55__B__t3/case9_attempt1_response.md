The failing assertion comes from Mockito 5's default inline mock maker. `CompositeGenerator.shrink` delegates to the chosen component's `shrink`, which is a final method on `Generator`. The inline mock maker intercepts final methods too, so the mocked `first.shrink(...)` returns an empty list instead of running the real delegation to `doShrink`. The fix restores the subclass mock maker for the core module's tests, as in the knowledge-base case. I have not run the build, so this relies on the knowledge-base case generalizing to this project.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```