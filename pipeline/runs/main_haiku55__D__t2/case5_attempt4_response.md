The breakage comes from the test-only SLF4J 1.x binding `org.simplify4u:slf4j-mock:2.2.0`. It ships `org.slf4j.impl.StaticLoggerBinder`, which SLF4J 2.x ignores, so `LoggerFactory` falls back to `NOPLogger`. The mock's annotation engine then casts that logger to its `ProxyMock` and fails. The fix is to upgrade the test binding to a release that supports SLF4J 2 (slf4j-mock 2.3.0). This keeps the required `slf4j-api` 2.0.2 and changes only the managed version in the POM.

I have not verified the artifact against the repository, so the version choice is the main risk.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -163,7 +163,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```