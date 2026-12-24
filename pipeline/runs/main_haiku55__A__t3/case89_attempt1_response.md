Mockito 5 made the inline mock maker the default. Under it, final methods on mocked classes are intercepted and return defaults, whereas the subclass mock maker in Mockito 4 let them run real code. The `SourceOfRandomness` mock in `CompositeGeneratorTest` likely has final helper methods used by `CompositeGenerator.shrink`, so the call returns an empty list instead of delegating to the stubbed `nextInt`. The fix restores the subclass mock maker for the core module's tests with a Mockito extension config file. The Mockito 5.3.1 dependency is unchanged.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```