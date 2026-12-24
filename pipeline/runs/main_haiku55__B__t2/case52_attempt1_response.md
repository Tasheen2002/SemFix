Mockito 5 switched its default mock maker from subclass to inline. Under the inline maker, final methods on the mocked `Generator` are intercepted and return defaults. So `CompositeGenerator.shrink` gets an empty list where the test expects `[3, 6]`. I restore the pre-5 subclass mock maker for the core module's tests, following the validated past fix. The dependency stays at 5.4.0.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```