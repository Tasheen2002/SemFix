Mockito 5 switched its default mock maker to the inline one, which also intercepts `final` methods. `Generator.shrink` is evidently final, so `first.shrink(...)` on the mock returns an empty list instead of delegating to the stubbed `doShrink`. The patch restores the subclass mock maker for core's test classpath, which matches the Mockito 4 behavior the tests were written against. It also adds an explicit cast in `CompositeGenerator.doShrink`, which fixes the compile error from the previous attempt.

```diff
diff --git a/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
new file mode 100644
--- /dev/null
+++ b/core/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker
@@ -0,0 +1 @@
+mock-maker-subclass
diff --git a/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java b/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
--- a/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
+++ b/core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
@@ -75,4 +75,6 @@
 
         Generator<?> choice = Items.chooseWeighted(shrinkers, random);
-        return new ArrayList<>(choice.shrink(random, larger));
+        @SuppressWarnings("unchecked")
+        Generator<Object> typed = (Generator<Object>) choice;
+        return new ArrayList<>(typed.shrink(random, larger));
     }
```