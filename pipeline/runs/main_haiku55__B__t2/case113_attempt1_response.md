Mockito 5.0 made the inline mock maker the default, while 4.x used the subclass mock maker. The failing OpenCensus tracer tests verify interactions on `Span`, `Tracer`, and `SpanBuilder`, which are abstract classes with final methods. Their expectations were written against the subclass behavior. I haven't confirmed the exact interaction that differs, but the knowledge base shows the same symptom resolved by restoring the subclass mock maker. The fix is to add the Mockito extension file to the `gax` module's test resources. This keeps the 5.1.0 dependency and restores the mock behavior the tests were written for.

```diff
diff --git a/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```