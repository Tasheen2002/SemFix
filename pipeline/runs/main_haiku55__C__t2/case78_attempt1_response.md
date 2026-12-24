The failure is a logging-binding mismatch. `slf4j-test` 1.2.0 supplies a 1.7-style `StaticLoggerBinder`, which SLF4J 2.x ignores, so the test's log capture gets no logger. I need to see how `JasmineResultLogger` obtains its logger before choosing a fix.

READ_FILE: src/main/java/com/github/searls/jasmine/format/JasmineResultLogger.java