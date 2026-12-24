The test depends on `slf4j-test` 1.2.0, which only ships an SLF4J 1.x `StaticLoggerBinder`. SLF4J 2.x ignores it, so `LoggerFactory` falls back to NOP and nothing is captured. Before choosing a fix, I need to see how `JasmineResultLogger` obtains its logger.

READ_FILE: src/main/java/com/github/searls/jasmine/format/JasmineResultLogger.java