The breakage comes from the logging binding, not the test code. slf4j-api 2.0 finds no provider because the only binding on the classpath is `logback-classic` 1.2.11, which targets slf4j 1.7 and is ignored. SLF4J then falls back to `NOPLogger`, and the tests' cast to `ch.qos.logback.classic.Logger` fails. Upgrading `logback-classic` to 1.4.5, which supports slf4j 2.x and Java 8, lets SLF4J bind to logback again. The slf4j-api dependency stays at 2.0.4.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,8 +150,8 @@
             <dependency>
                 <groupId>ch.qos.logback</groupId>
                 <artifactId>logback-classic</artifactId>
-                <version>1.2.11</version>
+                <version>1.4.5</version>
             </dependency>
             <dependency>
                 <groupId>org.slf4j</groupId>
                 <artifactId>slf4j-api</artifactId>
                 <version>2.0.4</version>
```