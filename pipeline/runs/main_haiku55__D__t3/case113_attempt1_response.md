Mockito 5 made the inline mock maker the default, replacing the subclass mock maker that 4.x used. The failing tests in `gax` mock opencensus types (`Tracer`, `SpanBuilder`, `Span`) and depend on the old mocking behavior. I'm restoring the pre-5 default for the gax test sources with a Mockito plugin resource. The mockito-core dependency stays at 5.1.0, and no tests or assertions change.

```diff
diff --git a/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```