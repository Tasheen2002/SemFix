The failure comes from `slf4j-mock` 2.2.0, which ships a SLF4J 1.7-style `StaticLoggerBinder`. SLF4J 2.x ignores that binder, falls back to `NOPLogger`, and the test's `ProxyMock` cast fails. Upgrading `slf4j-mock` to a release built for SLF4J 2.x (2.3.0) should make the mock provider load again. I haven't compiled or run this, so the version bump is the part to verify first.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -165,7 +165,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```