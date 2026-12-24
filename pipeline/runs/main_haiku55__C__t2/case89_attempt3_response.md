Mockito 5 makes the inline mock maker the default. That maker also intercepts `final` methods, so the mocked `first.shrink(...)` returns Mockito's default empty list instead of calling the stubbed `doShrink`. Mockito 4 used the subclass mock maker, which left `final` methods alone. The fix restores the subclass mock maker for the core test classpath. This does not touch the main sources or the test assertions.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```