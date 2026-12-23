Mockito 5 makes the inline mock maker the default. That mock maker can also intercept `final` methods, which the old subclass mock maker could not. The shrink test stubs `first.doShrink(...)`, but `CompositeGenerator.shrink` reaches a method on `Generator` that is now stubbed out and returns an empty list, so the expected `[3, 6]` never comes back. To restore the Mockito 4.11 mocking behavior that the tests were written against, I'm adding a `MockMaker` extension file to the core test resources, selecting `mock-maker-subclass`. This keeps the 5.1.1 dependency and changes no tests. The file is on the core test-jar classpath, so the generators and guava modules pick it up as well.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```