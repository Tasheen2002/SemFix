The previous patch left `slf4j-mock` in place, and its `ProxyMock` cast still fails under SLF4J 2. I need to see how `Environment` and `SignMojo` obtain their loggers before choosing a fix.

READ_FILE: src/main/java/org/simplify4u/plugins/sign/utils/Environment.java
READ_FILE: src/main/java/org/simplify4u/plugins/sign/SignMojo.java