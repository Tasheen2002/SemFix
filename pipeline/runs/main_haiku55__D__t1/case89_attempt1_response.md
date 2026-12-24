The failure comes from Mockito 5's default inline mock maker. Under the inline maker, mocked `SourceOfRandomness` and `Generator` calls behave differently from the subclass maker that 4.11 used, so `CompositeGenerator.shrink` no longer receives the stubbed `doShrink` result and returns an empty list. The fix restores the pre-5 default for the test classpath by adding a `mockito-extensions` config that selects `mock-maker-subclass`. This keeps the 5.3.1 dependency. Because the core test-jar is consumed by the generators and guava modules, the setting applies there too, which matches the mock behavior those tests had under 4.11.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
```