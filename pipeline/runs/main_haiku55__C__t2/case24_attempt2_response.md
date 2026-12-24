The slf4j-mock 2.3.0 test helper only works with slf4j 1.7. Under slf4j 2.x it finds no provider, so SLF4J falls back to `NOPLogger`, and its `ProxyMock` cast fails. I'm upgrading slf4j-mock to 2.4.0, which I expect to add an slf4j 2.x provider. I haven't verified that version against the build, so the test run is the check.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```