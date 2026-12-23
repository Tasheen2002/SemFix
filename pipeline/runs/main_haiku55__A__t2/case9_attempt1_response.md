Mockito 5 uses the inline mock maker by default. That maker also intercepts `final` methods, so the mocked `Generator.shrink(...)` returns Mockito's default empty list instead of running the real code that delegates to `doShrink`. The fix stubs and verifies `shrink` on the mock directly, which keeps the same expected result and the same selection check.

```diff
diff --git a/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java b/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java
--- a/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java
+++ b/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java
@@ -84,10 +84,10 @@
         when(second.canShrink(7)).thenReturn(false);
         when(third.canShrink(7)).thenReturn(true);
         when(first.types()).thenReturn(singletonList(Integer.class));
-        when(first.doShrink(random, 7)).thenReturn(asList(3, 6));
+        when(first.shrink(random, 7)).thenReturn(asList(3, 6));
         when(random.nextInt(9)).thenReturn(1);
 
         assertEquals(asList(3, 6), composite.shrink(random, 7));
-        verify(first, atLeastOnce()).doShrink(random, 7);
+        verify(first, atLeastOnce()).shrink(random, 7);
     }
 }
```