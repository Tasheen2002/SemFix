The failure is in `shrinkingChoosesAComponentCapableOfShrinkingTheValue`, which returns an empty list instead of `[3, 6]`. I need to see how `CompositeGenerator` picks a component to shrink before I can write a fix.

READ_FILE: core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java