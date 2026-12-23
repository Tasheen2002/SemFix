The failure is in `shrinkingChoosesAComponentCapableOfShrinkingTheValue`. Mockito 5 defaults to the inline mock maker, which intercepts final methods that the test previously let run for real. The fix is to restore the pre-5 subclass mock maker for the core module's tests, using the same approach as the knowledge-base case. The dependency stays at 5.1.1.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```