Mockito 5 made the inline mock maker the default. With it, `SourceOfRandomness` and `Generator` stubbing behaves differently from the subclass mock maker that Mockito 4 used. In `CompositeGeneratorTest`, the stubbed `doShrink` and `nextInt` calls no longer produce the expected interaction, so `shrink` returns an empty list. The fix is the same one the knowledge base validated for a similar breakage: restore the subclass mock maker for the core module's tests. The dependency stays at 5.3.1.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```