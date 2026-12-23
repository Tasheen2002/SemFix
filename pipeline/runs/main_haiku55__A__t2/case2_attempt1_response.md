The new slf4j-api 2.0.4 only accepts SLF4J 2.x providers. The project still pins `logback-classic` 1.2.11, which targets SLF4J 1.7, so SLF4J ignores it and falls back to a NOP logger. The tests then cast that logger to a Logback `Logger`, which throws the `ClassCastException`. The fix is to upgrade `logback-classic` to 1.4.5, which is built for SLF4J 2.x and still runs on Java 8. The `provided` scope keeps it on the test classpath, so the test casts will work.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.4.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```