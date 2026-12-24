The failing test mocks `SourceOfRandomness` and stubs `nextInt(9)`, and the composite's shrink then returns an empty list instead of `[3, 6]`. Mockito 5 made the inline mock maker the default, which can stub methods that the subclass maker left alone (such as `final` methods). That changes what the mocked calls do. The fix restores Mockito's pre-5 default mock maker for the core test classpath, as in the knowledge-base case, so the core tests run with the same mock behavior as under 4.11.0. The dependency stays at 5.2.0.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```