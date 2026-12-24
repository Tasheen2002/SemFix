The failure comes from `slf4j-mock` 2.2.0. It supplies a legacy SLF4J 1.x `StaticLoggerBinder`, which slf4j-api 2.0.0 ignores. `LoggerFactory` therefore falls back to `NOPLogger`, and the mock engine's cast to its proxy type fails. The fix is to upgrade `slf4j-mock` to a release that registers an SLF4J 2 `SLF4JServiceProvider`. This keeps `slf4j-api` at 2.0.0 and leaves the test code unchanged.

I have not verified that `org.simplify4u:slf4j-mock:2.3.0` exists or that it is SLF4J 2 compatible. If the build cannot resolve it, the next step is to check the available slf4j-mock versions.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -170,7 +170,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```