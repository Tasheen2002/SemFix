The failing test stubs `shrink` on mocked `Generator` components. Under Mockito 5's default inline mock maker, the final `Generator.shrink` method is also intercepted on those mocks, so it returns an empty list instead of delegating to the stubbed `doShrink`. The fix is to restore the subclass mock maker for the core module's tests, as in the past case. The dependency stays at 5.1.1.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```