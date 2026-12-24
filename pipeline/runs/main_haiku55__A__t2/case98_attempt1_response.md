Mockito 5 defaults to the inline mock maker, which also intercepts `final` methods. `Generator.shrink` is `final` and delegates to `doShrink`, so the mocked `first.shrink(...)` now returns Mockito's default empty list instead of calling the stubbed `doShrink`. The fix restores the Mockito 4 subclass mock maker for the core test classpath, so existing tests keep their previous mocking semantics while the dependency stays at 5.2.0.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```