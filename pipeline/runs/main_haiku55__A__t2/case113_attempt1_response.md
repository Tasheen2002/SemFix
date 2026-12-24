Mockito 5 makes the inline mock maker the default, replacing the subclass mock maker that 4.x used. The two failing tests verify interactions on mocked opencensus `Span`, `Tracer` and `SpanBuilder` objects, and those verifications no longer match under the inline maker. I haven't confirmed the exact mechanism, since the main `OpencensusTracer`/`OpencensusTracerFactory` sources weren't provided. Restoring the subclass mock maker for the `gax` module's tests returns mocking to the behavior these tests were written against. The Mockito 5.1.0 dependency stays in place.

```diff
diff --git a/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```