The failure is at the `shrink` assertion, so I need to see how `CompositeGenerator` picks a component and whether `Generator` has final methods that the mock stubs depend on.

READ_FILE: core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java
READ_FILE: core/src/main/java/com/pholser/junit/quickcheck/generator/Generator.java