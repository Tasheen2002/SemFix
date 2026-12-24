The failing assertion is in `shrink`, which returns an empty list, so I need to see how `CompositeGenerator` picks a component before choosing a fix.

READ_FILE: core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java