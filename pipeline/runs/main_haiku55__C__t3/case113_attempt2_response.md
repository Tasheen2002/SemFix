Mockito 5 switched the default mock maker to the inline one. Under inline mocking, `Tracer.getCurrentSpan()` (a final method) is intercepted and returns `null` instead of the span from the current gRPC/OpenCensus context. That breaks the implicit-parent assertion in `OpencensusTracerFactoryTest`. I can't confirm the exact cause of the `OpencensusTracerTest` failure from the log alone. The fix below restores the Mockito 4 default (subclass) mock maker for the gax module's tests while keeping Mockito 5.1.0. Without the full build log this is a best guess, not a verified fix.

```diff
diff --git a/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```