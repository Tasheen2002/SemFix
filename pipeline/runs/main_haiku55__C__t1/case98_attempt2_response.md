Mockito 5 uses the inline mock maker by default, which can also intercept `final` methods. `Generator.shrink` appears to be `final` and delegates to `doShrink`. Under the inline maker, `first.shrink(...)` on the mock returns an empty list instead of calling the stubbed `doShrink`, which is why the test gets `[]`. Mockito 4.11 used the subclass mock maker, which cannot intercept `final` methods. Selecting `mock-maker-subclass` in the test resources restores that behavior without touching the dependency version or the test.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```