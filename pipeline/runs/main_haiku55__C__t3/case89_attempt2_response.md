Mockito 5 uses the inline mock maker by default, so `final` methods on mocks are intercepted and return defaults. `Generator.shrink` is final, so the stubbed `first.shrink(...)` returns an empty list instead of running the real logic that delegates to `doShrink`. The fix is to call the overridable `doShrink` on the chosen component. The outer `composite.shrink` is still the real final method, so any filtering it applies is unchanged.

```diff
diff --git a/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java b/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
--- a/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
+++ b/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
@@ -60,7 +60,8 @@
         List<Weighted<Generator<?>>> shrinkers =
             composed.stream()
                 .filter(w -> w.item.canShrink(larger))
                 .collect(toList());
 
-        Generator<?> choice = Items.chooseWeighted(shrinkers, random);
-        return new ArrayList<>(choice.shrink(random, larger));
+        Generator<Object> choice =
+            (Generator<Object>) Items.chooseWeighted(shrinkers, random);
+        return new ArrayList<>(choice.doShrink(random, larger));
     }
```