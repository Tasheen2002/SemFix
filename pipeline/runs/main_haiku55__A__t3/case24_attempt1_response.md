The slf4j-mock 2.3.0 test helper only ships a 1.7-style `StaticLoggerBinder`. SLF4J 2.x ignores that binding, so `LoggerFactory` falls back to `NOPLogger` and the mock's `ProxyMock` cast fails. The fix is to upgrade slf4j-mock to a release that registers an SLF4J 2 `SLF4JServiceProvider`. I chose 2.4.0 from memory without checking the release, so confirm that version exists and supports slf4j 2.0.4 before merging.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -182,5 +182,5 @@
             <groupId>org.simplify4u</groupId>
             <artifactId>slf4j-mock</artifactId>
-            <version>2.3.0</version>
+            <version>2.4.0</version>
         </dependency>
 
```