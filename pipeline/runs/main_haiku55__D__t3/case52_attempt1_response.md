The failing test stubs `SourceOfRandomness` (a class that Mockito 5's default inline mock maker now intercepts, including its final methods), so the shrink path gets default values instead of the stubbed `doShrink` result. I'm restoring the pre-5 subclass mock maker for the core test sources, which keeps Mockito 5.4.0 in place. This follows the validated knowledge-base fix, adapted to the `core` module.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```