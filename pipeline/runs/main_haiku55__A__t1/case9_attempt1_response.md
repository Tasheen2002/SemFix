Mockito 5 uses the inline mock maker by default, which also intercepts `final` methods. In junit-quickcheck, `Generator.shrink` is a `final` wrapper around `doShrink`. The mocked `first.shrink(...)` therefore returns an empty list instead of delegating to the stubbed `doShrink`, which explains the `[]` result. The fix is to stub and verify `shrink` on the component mock directly, so the test no longer depends on how `final` methods are mocked. The `doShrink` stub is replaced because the composite now reaches the component through `shrink`.

```diff
diff --git a/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java b/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java
--- a/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java
+++ b/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java
@@ -86,11 +86,11 @@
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