The slf4j-api 2.0.1 upgrade leaves logback-classic 1.2.11 on the classpath. That version is an SLF4J 1.7 provider, so SLF4J 2 ignores it and falls back to `NOPLogger`. The test's `(Logger) LoggerFactory.getLogger(...)` cast then fails. The fix is to upgrade logback-classic to 1.3.5, an SLF4J 2 provider, and keep the slf4j-api upgrade. This matches the validated companion upgrade in the knowledge base. I estimated the hunk's line numbers from the omitted pom excerpt, so `git apply` may need to match context rather than line numbers.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -170,5 +170,5 @@
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.3.5</version>
         </dependency>
         <dependency>
```