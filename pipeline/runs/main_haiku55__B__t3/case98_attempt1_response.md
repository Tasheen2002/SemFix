The failure comes from Mockito 5's new default mock maker. Mockito 5 uses the inline mock maker, which also intercepts `final` methods. Before the update, Mockito 4 used the subclass mock maker, which leaves `final` methods running their real code. `CompositeGeneratorTest` depends on the older behavior, so the stubbed `random`/component interactions no longer match and `shrink` returns an empty list. The fix restores the subclass mock maker for the core module's tests, matching the validated knowledge-base fix. The Mockito dependency stays at 5.2.0.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```