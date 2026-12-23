The `slf4j-mock` 2.2.0 test library only registers an SLF4J 1.x binding (`StaticLoggerBinder`). SLF4J 2.x ignores it and falls back to `NOPLogger`, so the test's logger cast fails. I'm upgrading `slf4j-mock` to 3.0.0, which I believe is the SLF4J 2-compatible release, so its provider is picked up. I have not verified that version against the repository, so treat it as the most likely fix rather than a confirmed one.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -270,7 +270,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>3.0.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```