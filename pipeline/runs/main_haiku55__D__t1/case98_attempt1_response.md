Mockito 5 makes inline mocking the default. Under that mock maker, the final `Generator.shrink` method is intercepted, so the composite's call to it returns Mockito's default empty list instead of running the real code that delegates to the stubbed `doShrink`. This is the same final-method change seen in the past case. I'm restoring the pre-5 subclass mock maker for the core module's tests with a Mockito extension resource. The subclass maker is still supported in Mockito 5.2.0, and it is the mode these tests passed under before the update.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```