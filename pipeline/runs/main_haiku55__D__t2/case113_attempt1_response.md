Mockito 5 made the inline mock maker the default. The failing tests mock OpenCensus classes (`Span`, `SpanBuilder`, `Tracer`) whose methods include `final` ones such as `end()` and `putAttribute(...)`. Under the inline mock maker those calls are intercepted differently, so the recorded interactions and `verify`/`verifyNoMoreInteractions` results no longer match what the tests expect. Restoring the pre-5 subclass mock maker for the gax module's tests returns the old interaction semantics. The dependency stays at 5.1.0.

```diff
diff --git a/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```