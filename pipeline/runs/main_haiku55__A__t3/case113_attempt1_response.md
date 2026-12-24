Mockito 5.0 made the inline mock maker the default, replacing the subclass maker that Mockito 4 used. The failing tests mock abstract, non-final OpenCensus types (`Tracer`, `SpanBuilder`, `Span`), so restoring the subclass maker should reproduce the pre-update mocking behavior. I haven't run the build, so this is a likely fix rather than a verified one. The change adds a Mockito plugin config for the `gax` module's tests and leaves the Mockito 5.1.0 dependency in place.

```diff
diff --git a/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```