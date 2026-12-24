The Mockito 5 default mock maker is now inline, which changes how these tests' mocks of OpenCensus types (`Tracer`, `SpanBuilder`, `Span`) behave. Before the update, Mockito 4 used the subclass mock maker. Restoring that for the `gax` module's tests, using Mockito's documented migration option, returns the tests to their previous behavior while keeping `mockito-core` at 5.1.0.

```diff
diff --git a/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```