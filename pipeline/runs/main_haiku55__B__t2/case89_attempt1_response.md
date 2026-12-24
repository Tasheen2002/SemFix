Mockito 5 made the inline mock maker the default. Under inline mocking, the mocked `SourceOfRandomness` and `Generator` stubs in `CompositeGeneratorTest` don't behave the way the test expects, so `shrink` returns an empty list instead of `[3, 6]`. The fix is to restore the pre-5 subclass mock maker for the core module's tests with a `mockito-extensions` config file. The dependency stays at 5.3.1.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```