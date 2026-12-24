Mockito 5 uses the inline mock maker by default, so it can stub `final` methods. `Generator.shrink(...)` is `final`, so `first.shrink(random, 7)` in the test returns an empty list instead of delegating to the mocked `canShrink`/`doShrink`. `CompositeGenerator.doShrink` already filters components with `canShrink` before choosing one, so it can call the chosen component's `doShrink` directly. That skips the `final` entry point and keeps the same behavior for real generators.

```diff
diff --git a/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java b/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
--- a/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
+++ b/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
@@ -74,5 +74,7 @@
                 .collect(toList());
 
-        Generator<?> choice = Items.chooseWeighted(shrinkers, random);
-        return new ArrayList<>(choice.shrink(random, larger));
+        @SuppressWarnings("unchecked")
+        Generator<Object> choice =
+            (Generator<Object>) Items.chooseWeighted(shrinkers, random);
+        return new ArrayList<>(choice.doShrink(random, larger));
     }
```