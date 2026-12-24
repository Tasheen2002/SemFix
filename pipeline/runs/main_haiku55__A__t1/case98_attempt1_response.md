Mockito 5 makes the inline mock maker the default, replacing the subclass mock maker that Mockito 4 used. The failing `CompositeGeneratorTest` stubs `SourceOfRandomness` and `Generator` mocks, and the composite returns an empty list instead of the stubbed `[3, 6]`. I couldn't see `CompositeGenerator`'s source, so I haven't confirmed which mocking difference causes this. Pinning the core module's test mock maker back to `mock-maker-subclass` restores the Mockito 4 mocking behavior that the other core tests were written against, and it keeps `mockito-core` at 5.2.0. If this doesn't resolve the failure, the next step is to read `CompositeGenerator.shrink` and check how it selects a component.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```