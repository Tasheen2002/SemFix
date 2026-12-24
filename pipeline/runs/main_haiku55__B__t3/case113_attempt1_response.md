The failing tests use Mockito's default mock maker, which changed from subclass to inline in Mockito 5. The inline maker can produce different stubbing and verification results for these opencensus mocks (`Tracer`, `SpanBuilder`, `Span`). Restoring the subclass mock maker for the gax module's tests, as the validated past fix did, keeps the Mockito 5 upgrade while restoring the previous mocking behavior. Other gax tests that mock final classes could be affected, so the full module test run should be checked.

```diff
diff --git a/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```