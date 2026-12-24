The likely cause is that `slf4j-test:1.2.0` only ships the SLF4J 1.7 `StaticLoggerBinder`, which slf4j 2.x ignores, so the logger falls back to NOP and nothing is captured. I need to see the logger class before choosing a fix.

READ_FILE: src/main/java/com/github/searls/jasmine/format/JasmineResultLogger.java