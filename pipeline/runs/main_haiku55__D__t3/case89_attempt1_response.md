The failing test stubs `first.doShrink`, `random.nextInt`, and `first.types()` on mocks. Mockito 5 uses the inline mock maker by default, which changes how mocks are created and how calls on them are intercepted, so the composite generator's shrink path no longer gets the stubbed result. The fix is to restore the subclass mock maker that 4.11 used by default, via the `mockito-extensions` config in the core module's test resources. This is the same approach the knowledge-base case validated. The dependency stays at 5.3.1.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```