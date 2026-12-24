Mockito 5 uses the inline mock maker by default, while 4.x used the subclass mock maker. The OpenCensus `Span`/`Tracer` mocks in these tests behave differently under inline mocking, so verifications fail. The fix restores the subclass mock maker for the gax module's tests with a Mockito extension config file. This keeps Mockito 5.1.0 and changes only test-time mock behavior.

```diff
diff --git a/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/gax/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```