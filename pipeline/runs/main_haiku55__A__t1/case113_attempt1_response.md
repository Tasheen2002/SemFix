Mockito 5.0 made the inline mock maker the default. The two failing tests mock opencensus `Span`/`SpanBuilder`/`Tracer`, and their expectations were written against Mockito 4's default subclass mock maker, so the inline maker changes how those mocks intercept calls. The fix restores the subclass mock maker for the gax test classpath via the Mockito extension config file. This keeps the Mockito 5.1.0 dependency unchanged. I haven't run the build, and the diagnosis is inferred from the failing tests and Mockito's documented default change rather than from the log's error messages, which are not in the provided output.

```diff
diff --git a/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```