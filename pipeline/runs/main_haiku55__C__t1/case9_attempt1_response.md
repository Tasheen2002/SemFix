The failure is in `shrink`, and the cause depends on how `CompositeGenerator` picks a component, so I need to read it before patching.

READ_FILE: core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java