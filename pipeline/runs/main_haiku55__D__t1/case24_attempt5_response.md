The failure comes from `org.simplify4u:slf4j-mock:2.3.0`. It is an SLF4J 1.x test binding (`org.slf4j.impl.StaticLoggerBinder`), so SLF4J 2.0.4 ignores it and falls back to `NOPLogger`. The test support then casts that logger to its `ProxyMock` and fails. I'm upgrading `slf4j-mock` to `2.4.0`, which I believe adds SLF4J 2 provider support, so its provider is picked up and the `ProxyMock` cast succeeds. The `slf4j-api` update is kept.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -182,7 +182,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```