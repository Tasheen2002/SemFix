The failure comes from `org.simplify4u:slf4j-mock:2.3.0`. That library is an SLF4J 1.x test provider that registers through the old `StaticLoggerBinder`. SLF4J 2.x ignores it and falls back to `NOPLogger`, so the mock engine's cast to `ProxyMock` fails. The fix is to upgrade `slf4j-mock` to a release that supports SLF4J 2, which is the companion-dependency approach the past cases used. I have not verified that 2.4.0 is the exact release that adds SLF4J 2 support, so the build should be checked after applying it.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -196,7 +196,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```