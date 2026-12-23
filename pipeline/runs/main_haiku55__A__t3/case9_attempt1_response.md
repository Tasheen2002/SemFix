The likely cause is that Mockito 5 uses the inline mock maker by default, which can also intercept `final` methods. If `Generator.shrink(...)` is a final template method that delegates to the overridable `doShrink(...)`, the mocked `first` now returns Mockito's default empty list from `shrink` and never reaches the stubbed `doShrink`. I couldn't see `Generator` or `CompositeGenerator` in the provided files, so this is inferred from the failure. The fix makes the `first` mock call real methods by default. Its stubs (`canShrink`, `types`, `doShrink`) still take precedence, so the test's expectations stay the same.

```diff
diff --git a/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java b/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java
--- a/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java
+++ b/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java
@@ -40,6 +40,7 @@
 import org.junit.Rule;
 import org.junit.Test;
+import org.mockito.Answers;
 import org.mockito.Mock;
 import org.mockito.junit.MockitoJUnit;
 import org.mockito.junit.MockitoRule;
@@ -49,3 +50,3 @@
 
     private CompositeGenerator composite;
-    @Mock private Generator<Integer> first;
+    @Mock(answer = Answers.CALLS_REAL_METHODS) private Generator<Integer> first;
     @Mock private Generator<Integer> second;
```