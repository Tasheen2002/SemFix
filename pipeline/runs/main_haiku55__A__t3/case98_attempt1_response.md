Mockito 5.0 made the inline mock maker the default, replacing the subclass maker that Mockito 4.11 used. The failing test mocks `SourceOfRandomness` and `Generator`, and under the new default the stubbed `random`/`doShrink` interactions return empty results. I can't see `CompositeGenerator`'s source, so this diagnosis is inferred from the failure and the Mockito change notes, not confirmed by reproducing it. The patch restores the previous subclass mock maker for the `core` test classpath with a Mockito extension config file. The dependency stays at 5.2.0.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```