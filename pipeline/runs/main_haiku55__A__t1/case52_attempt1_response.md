Mockito 5 defaults to the inline mock maker, which also intercepts `final` methods. Before, a mocked `final` method like `Generator.shrink` ran its real body and delegated to the stubbed `doShrink`. Now it returns Mockito's default empty list, which matches the `was:<[]>` failure. The test is meant to check delegation to `doShrink`, so I'm making the `shrink` call on the `first` mock run the real method. This is inferred from the failure, since `CompositeGenerator` and `Generator` weren't provided.

```diff
diff --git a/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java b/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java
--- a/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java
+++ b/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java
@@ -30,4 +30,5 @@
 import static org.junit.Assert.assertFalse;
 import static org.junit.Assert.assertTrue;
 import static org.mockito.Mockito.atLeastOnce;
+import static org.mockito.Mockito.doCallRealMethod;
 import static org.mockito.Mockito.verify;
@@ -83,3 +84,4 @@
         when(first.types()).thenReturn(singletonList(Integer.class));
+        doCallRealMethod().when(first).shrink(random, 7);
         when(first.doShrink(random, 7)).thenReturn(asList(3, 6));
         when(random.nextInt(9)).thenReturn(1);
```