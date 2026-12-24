The failure comes from `slf4j-mock` 2.3.0, which ships a legacy `org.slf4j.impl.StaticLoggerBinder`. slf4j-api 2.x ignores that binder and falls back to `NOPLogger`, so the mock's logger cast fails. I'm upgrading `slf4j-mock` to 2.4.0, which I believe adds an slf4j 2.x service provider. I haven't verified that version against the build, so check it if the tests still fail.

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