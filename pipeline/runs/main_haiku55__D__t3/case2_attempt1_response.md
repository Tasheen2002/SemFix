The `slf4j-api` 2.0.4 upgrade no longer detects logback-classic 1.2.11 as a provider, because that version only ships the SLF4J 1.x `StaticLoggerBinder`. SLF4J falls back to `NOPLogger`, and the tests cast the root logger to `ch.qos.logback.classic.Logger`, which throws. Upgrading logback-classic to 1.3.5, an SLF4J 2.x provider, restores a real logback logger. It also matches the companion-upgrade fix from the knowledge base. Since the managed version is the only one declared, changing it in `dependencyManagement` is enough.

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