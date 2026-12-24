The failure is at line 90, the `shrink` assertion. I need to see how `Generator.shrink` and `CompositeGenerator` call the mocked `first` generator before choosing a fix.

READ_FILE: core/src/main/java/com/pholser/junit/quickcheck/generator/Generator.java
READ_FILE: core/src/main/java/com/pholser/junit/quickcheck/internal/generator/CompositeGenerator.java