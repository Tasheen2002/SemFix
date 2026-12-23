The failure is in `CompositeGeneratorTest`, where the stubbed `first.doShrink(random, 7)` returns an empty list. Mockito 5 made the inline mock maker the default, and the test's mocks behave differently under it. The knowledge base shows the same kind of breakage fixed by restoring the pre-5 default, `mock-maker-subclass`, through a test resource. I'm applying that to the core module's test classpath, where the failing test lives. The Mockito dependency stays at 5.1.1.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```