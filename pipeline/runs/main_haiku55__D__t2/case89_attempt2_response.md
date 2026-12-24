Mockito 5 uses the inline mock maker by default. That maker also intercepts `final` methods, so `Generator.shrink(...)`, which is `final`, is stubbed on the mock and returns an empty list. The test then gets `[]` instead of `[3, 6]`. The fix is to restore the subclass mock maker for the core module's tests, as in the knowledge-base case. The dependency stays at 5.3.1.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```