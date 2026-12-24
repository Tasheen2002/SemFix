Mockito 5 makes the inline mock maker the default. That maker also intercepts `final` methods, so the mocked `Generator.shrink(...)`, which is final, returns an empty list instead of delegating to the stubbed `doShrink`. The fix restores the subclass mock maker that Mockito 4.11 used by default, via the standard `mockito-extensions` configuration file in the core test resources. The Mockito dependency stays at 5.2.0.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```