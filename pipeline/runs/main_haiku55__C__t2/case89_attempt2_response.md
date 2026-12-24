The test uses a mocked `Generator` and expects `CompositeGenerator` to reach the mock's `doShrink`. With Mockito 5, the default inline mock maker also intercepts `final` methods. If `Generator.shrink` is `final`, the call `choice.shrink(...)` hits the mock and returns an empty list instead of running the real code path to `doShrink`. Calling the public `doShrink` directly from `CompositeGenerator` avoids that interception. The outer `composite.shrink(...)` is still the real method, so the top-level behavior is unchanged. I haven't run the build, so this rests on that reading of the failure.

```diff
diff --git a/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java b/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
--- a/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
+++ b/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
@@ -75,5 +75,5 @@
 
         Generator<?> choice = Items.chooseWeighted(shrinkers, random);
-        return new ArrayList<>(choice.shrink(random, larger));
+        return new ArrayList<>(choice.doShrink(random, larger));
     }
 
```