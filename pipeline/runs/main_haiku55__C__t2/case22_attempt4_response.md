The failure comes from `slf4j-mock` 2.2.0, which was built for SLF4J 1.7. SLF4J 2.x ignores its `StaticLoggerBinder`, so the logger falls back to `NOPLogger`, and the test code's cast to `ProxyMock` fails. The fix is to upgrade the test-scoped `slf4j-mock` companion to 2.3.0, which targets SLF4J 2.x. I have not verified that 2.3.0 is published, and I did not inspect the code that performs the `ProxyMock` cast, so this patch relies on that assumption.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -181,7 +181,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```