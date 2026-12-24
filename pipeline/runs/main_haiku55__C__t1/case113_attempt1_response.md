Mockito 5 makes the inline mock maker the default, while Mockito 4 used the subclass mock maker. The failing tests mock opencensus `Span`, `Tracer`, and `SpanBuilder` in ways that depend on the subclass behavior, so the inline mocks behave differently. I'm restoring the subclass mock maker for the `gax` module's tests with a Mockito extension config file. The dependency stays at 5.1.0, and no test or assertion changes. Previously passing tests ran under the subclass maker, so they should keep passing.

```diff
diff --git a/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```