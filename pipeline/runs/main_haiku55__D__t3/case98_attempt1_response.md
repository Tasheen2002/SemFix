Mockito 5 made the inline mock maker the default. Under inline mocking, final methods on the mocked `Generator` and `SourceOfRandomness` are intercepted, so `CompositeGenerator.shrink` no longer reaches the stubbed `doShrink` and returns an empty list. Restoring the pre-5 subclass mock maker for the core module's tests brings back the behavior these tests were written against. I haven't read `CompositeGenerator` itself, so this follows the validated past fix rather than a confirmed trace of the call path.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```