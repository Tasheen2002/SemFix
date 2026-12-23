The failure comes from `logback-classic` 1.2.11, which is built for SLF4J 1.7 and binds through `org.slf4j.impl.StaticLoggerBinder`. SLF4J 2.x ignores that binding (as the console output shows), so it falls back to the NOP logger. Tests that cast `LoggerFactory.getLogger(...)` to `ch.qos.logback.classic.Logger` then fail, and the static initializers in the `ServiceResource*Test` classes fail with them. The fix is to move logback to a 1.3.x release, which targets the SLF4J 2.x API. The slf4j-api 2.0.1 declaration stays unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -262,5 +262,5 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
```