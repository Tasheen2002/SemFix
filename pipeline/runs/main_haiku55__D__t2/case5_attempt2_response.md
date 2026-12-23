The failure comes from `slf4j-mock` 2.2.0, which is built for SLF4J 1.7. It supplies its logger binding through `org.slf4j.impl.StaticLoggerBinder`, which SLF4J 2.x ignores, so `LoggerFactory` returns `NOPLogger`. The mock's `LoggerAnnotationEngine` then casts that logger to its `ProxyMock` and fails. I'm upgrading `slf4j-mock` to 2.3.0, which I believe adds SLF4J 2 support; I have not verified that release or this build. The `slf4j-api` upgrade stays at 2.0.2.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
             </dependency>
 
             <!-- dependency coverage -->
```