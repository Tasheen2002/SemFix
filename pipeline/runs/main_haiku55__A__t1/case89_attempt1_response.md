Mockito 5 switched to the inline mock maker by default, which can intercept `final` methods. The test stubs `doShrink`, but the composite calls the public `shrink`, which is `final` in `Generator`. Under Mockito 4 the real `shrink` ran and delegated to the stubbed `doShrink`. Under Mockito 5 the mocked `shrink` is intercepted and returns an empty list. The fix is to stub and verify `shrink` directly, which is the method the composite actually calls. The dependency stays at 5.3.1.

```diff
diff --git a/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java b/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java
--- a/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java
+++ b/core/src/test/java/com/pholser/junit/quickcheck/internal/generator/CompositeGeneratorTest.java
@@ -80,11 +80,11 @@ public class CompositeGeneratorTest {
         when(first.canShrink(7)).thenReturn(true);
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