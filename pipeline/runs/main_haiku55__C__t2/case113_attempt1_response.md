Mockito 5 makes the inline mock maker the default. That maker also intercepts `final` methods, and the OpenCensus `Span` and `Tracer` classes have several `final` helpers such as `end()`, `addAnnotation(String, Map)` and `spanBuilder(...)`. Their behavior under mocks therefore changes, which breaks the verifications in these two tests. I haven't seen `OpencensusTracer.java`, so this is inferred from the failing lines rather than confirmed. Registering the subclass mock maker for the `gax` module's tests restores the Mockito 4 semantics these tests were written against. Mockito stays at 5.1.0.

```diff
diff --git a/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```