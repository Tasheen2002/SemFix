The failure is a value mismatch (`[]` instead of `[3, 6]`) in `shrink`, so I need to see how `CompositeGenerator` selects and calls its component before I can say what changed.

READ_FILE: core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java