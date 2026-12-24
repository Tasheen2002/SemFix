The failing test stubs `first.doShrink(...)` on a mock, but `CompositeGenerator.doShrink` calls `choice.shrink(...)`. `Generator.shrink` is a final wrapper, and Mockito 5's inline mock maker intercepts final methods, so the mock's `shrink` returns an empty list instead of delegating to the stubbed `doShrink`. Calling `doShrink` on the chosen component directly matches what the test expects and what the component's own shrinking logic provides.

I haven't verified `Generator.shrink` in the dependency source, so this assumes `shrink` only forwards to `doShrink` with no extra filtering. If it does add filtering, that logic would need to move into `CompositeGenerator`.

```diff
diff --git a/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java b/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
--- a/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
+++ b/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
@@ -74,5 +74,5 @@
 
         Generator<?> choice = Items.chooseWeighted(shrinkers, random);
-        return new ArrayList<>(choice.shrink(random, larger));
+        return new ArrayList<>(choice.doShrink(random, larger));
     }
 
```