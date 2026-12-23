Mockito 5 makes the inline mock maker the default, and that maker also intercepts `final` methods. `Generator.shrink` appears to be `final` and delegates to the overridable `doShrink`. Under Mockito 4's subclass maker, `first.shrink(...)` ran the real code and reached the stubbed `doShrink`, returning `[3, 6]`. Under Mockito 5 the mock's `shrink` is stubbed to return an empty list, which matches the `was:<[]>` failure. I can't see `Generator.java`, so this is inferred from the symptom rather than confirmed. The fix restores the previous mock-maker for the core module's tests via a test resource, keeping `mockito-core` at 5.1.1.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```