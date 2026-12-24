The 2.x SLF4J API no longer uses the old `StaticLoggerBinder` lookup. `slf4j-mock` 2.2.0 only ships that old binding, so SLF4J falls back to `NOPLogger` and the mock's logger cast fails. I'm moving `slf4j-mock` to 2.3.0, which I believe adds an SLF4J 2.x service provider. I have not verified that version against the registry, so if the tests still fail, the next step is to check the slf4j-mock release notes for the first version that supports SLF4J 2.x. The `slf4j-api` 2.0.0 requirement stays as it is.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -186,8 +186,8 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```