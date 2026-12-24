The slf4j-mock 2.2.0 test helper only ships a legacy SLF4J 1.x `StaticLoggerBinder`. SLF4J 2.0 ignores that binding and falls back to `NOPLogger`, so the mock's annotation engine cannot cast the logger to its `ProxyMock` type. The fix is to move to a slf4j-mock release that registers an SLF4J 2 `SLF4JServiceProvider`. The previous attempt's version still failed, so this patch moves to a later release. I have not verified that the new version resolves the failure.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```