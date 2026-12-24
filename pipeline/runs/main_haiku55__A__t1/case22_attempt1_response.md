The slf4j-mock 2.2.0 test binding is a `StaticLoggerBinder` built for slf4j 1.x. slf4j 2.0 ignores it because it targets versions prior to 1.8, so `LoggerFactory` falls back to `NOPLogger`. The tests expect the mock logger (`ProxyMock`), which causes the `ClassCastException`. The fix is to upgrade slf4j-mock to a release that provides the slf4j 2.x `SLF4JServiceProvider`. I haven't verified that 2.3.0 is published or that it has this provider, so check it against the repository before relying on this change.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -178,7 +178,7 @@
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```