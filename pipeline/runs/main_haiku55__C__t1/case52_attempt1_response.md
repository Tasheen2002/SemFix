The failure is in `CompositeGeneratorTest.shrinkingChoosesAComponentCapableOfShrinkingTheValue`, which returns an empty list where it expects `[3, 6]`. I need to see how `CompositeGenerator` picks a component before I can pin down the cause.

READ_FILE: core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java