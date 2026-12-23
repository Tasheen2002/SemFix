The `slf4j-api` 2.x line only binds to providers that implement the SLF4J 2 `SLF4JServiceProvider` interface. The project still has `logback-classic` 1.2.11, which is an SLF4J 1.x binding, so SLF4J finds no provider and falls back to `NOPLogger`. The tests then cast the logger to `ch.qos.logback.classic.Logger` and fail. The fix is to upgrade logback-classic to 1.3.5, which is the SLF4J 2 compatible release. Java 8 remains supported. The dependency is `provided` in the main build, so test classpaths still pick it up.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -118,7 +118,7 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.3.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
```