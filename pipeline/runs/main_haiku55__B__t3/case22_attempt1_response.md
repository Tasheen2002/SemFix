The failure comes from `org.simplify4u:slf4j-mock:2.2.0`, a test-scoped SLF4J 1.x binding (it provides `org.slf4j.impl.StaticLoggerBinder`, which the console output says was ignored). With slf4j-api 2.0.0 the binding is no longer discovered, so `LoggerFactory` falls back to `NOPLogger`, and the tests' cast to `ProxyMock` fails. The fix is a companion upgrade of `slf4j-mock` to a release built for SLF4J 2. I'm relying on my recollection that 2.3.0 is that release; I haven't verified it against the repository. The dependency version in `pom.xml` is the only change, so no test code is touched.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -205,7 +205,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```