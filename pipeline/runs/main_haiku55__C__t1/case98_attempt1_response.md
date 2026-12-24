Mockito 5 made the inline mock maker the default. Unlike the subclass mock maker that Mockito 4 used, the inline maker can also stub `final` methods. `Generator.shrink` appears to be `final` and delegates to `doShrink`, which the test stubs. With inline mocking, the call to `first.shrink(...)` is intercepted and returns the mock default `[]`, so the stubbed `doShrink` is never reached. Switching the core test module back to the subclass mock maker restores the Mockito 4 behavior. The dependency stays at 5.2.0, and no tests change. I haven't inspected `Generator` or `CompositeGenerator`, so this rests on that inference.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```