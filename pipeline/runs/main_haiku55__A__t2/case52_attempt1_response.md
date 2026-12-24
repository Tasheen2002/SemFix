Mockito 5 switched its default mock maker from subclassing to inline bytecode instrumentation. The inline maker can intercept `final` methods, which the subclass maker could not. The likely effect here is that a `final` method on `Generator` (such as the one `CompositeGenerator` delegates to during shrinking) is now intercepted on the mock and returns the default empty list, instead of running the real code that calls the stubbed `doShrink`. I haven't seen `CompositeGenerator` or `Generator`, so this is an inference from the symptom. The fix restores the Mockito 4 default for the core test module by registering the subclass mock maker. The dependency stays at 5.4.0, and because the core tests previously ran under the subclass maker, they should keep their old behavior.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```