Mockito 5 uses the inline mock maker by default, which can also intercept final and static methods. The failing test stubs `SourceOfRandomness` and `Generator` and expects `CompositeGenerator.shrink` to return the stubbed `[3, 6]`, but under the inline maker the mock's behavior differs and it returns an empty list. The fix is to restore the pre-5 subclass mock maker for the core module's tests, using the same approach as the validated past case. The dependency stays at 5.3.1.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1,1 @@
+mock-maker-subclass
```